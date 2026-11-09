// Export a private, address-only recomp-toolkit v3 map from an analyzed PE.
// @category Montezuma

import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.Instruction;
import ghidra.program.model.listing.Listing;
import ghidra.program.model.symbol.Reference;

import java.io.BufferedWriter;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;
import java.util.TreeSet;
import java.util.stream.Collectors;

public class ExportMontezumaCodeMap extends GhidraScript {
    private static String hex(Address address) {
        return String.format(Locale.ROOT, "%08x", address.getOffset());
    }

    private static void line(BufferedWriter out, String... fields) throws IOException {
        out.write(String.join("\t", fields));
        out.write('\n');
    }

    private static void span(BufferedWriter out, Address owner, Address start, StringBuilder lengths,
            int bytes) throws IOException {
        line(out, owner.equals(start) ? "" : hex(owner), hex(start),
                Integer.toString(bytes), lengths.toString());
    }

    @Override
    protected void run() throws Exception {
        String[] args = getScriptArgs();
        if (args.length != 2 || !args[1].matches("[0-9a-fA-F]{64}")) {
            throw new IllegalArgumentException("Usage: ExportMontezumaCodeMap.java NEW_OUTPUT_DIR EXPECTED_SHA256");
        }
        String sha = currentProgram.getExecutableSHA256();
        if (sha == null || !sha.equalsIgnoreCase(args[1])) {
            throw new IllegalArgumentException("Input SHA-256 mismatch: " + sha);
        }
        if (currentProgram.getAddressFactory().getDefaultAddressSpace().getSize() != 32) {
            throw new IllegalArgumentException("32-bit program required");
        }

        Path output = Path.of(args[0]).toAbsolutePath();
        Listing listing = currentProgram.getListing();
        var manager = currentProgram.getFunctionManager();
        // Observed callbacks and relocation-backed object method addresses
        // missing from the translator dispatch table. A few no-op callbacks
        // are literal RET instructions within an existing function body.
        var callbackEntries = new TreeMap<Address, String[]>();
        for (long callback : new long[]{
                0x004474d8L, 0x004476e4L, 0x004477c4L, 0x00450724L, 0x00451150L,
                0x00469500L, 0x0046b420L, 0x0046b620L, 0x0046bcf0L, 0x0046be18L,
                0x0046e224L}) {
            Address at = toAddr(callback);
            if (!currentProgram.getMemory().getExecuteSet().contains(at)) {
                throw new IOException("Callback lies outside executable code: " + at);
            }
            if (listing.getInstructionAt(at) == null && !disassemble(at)) {
                throw new IOException("Callback cannot be disassembled: " + at);
            }
            Function owner = manager.getFunctionContaining(at);
            if (owner == null) {
                if (createFunction(at, null) == null) {
                    throw new IOException("Callback function could not be created: " + at);
                }
            } else if (!owner.getEntryPoint().equals(at)) {
                callbackEntries.put(at, new String[]{hex(owner.getEntryPoint()), "data"});
            }
        }
        Files.createDirectory(output);
        var noReturn = new TreeMap<Address, String>();
        var entries = new TreeMap<>(callbackEntries);
        int functionCount = 0, instructionCount = 0, instructionBytes = 0;
        try (var spans = Files.newBufferedWriter(output.resolve("spans.tsv"));
                var tables = Files.newBufferedWriter(output.resolve("tables.tsv"));
                var names = Files.newBufferedWriter(output.resolve("function-names.tsv"));
                var missing = Files.newBufferedWriter(output.resolve("unresolved-flow.tsv"))) {
            line(spans, "function", "start", "bytes", "lengths");
            line(tables, "function", "site", "targets");
            line(names, "address", "name", "convention");
            line(missing, "function", "site", "kind");
            var functions = manager.getFunctions(true);
            while (functions.hasNext()) {
                monitor.checkCancelled();
                Function function = functions.next();
                Address owner = function.getEntryPoint();
                if (listing.getInstructionAt(owner) == null ||
                        !currentProgram.getMemory().getExecuteSet().contains(owner)) {
                    continue;
                }
                if (function.hasNoReturn()) {
                    noReturn.put(owner, "function");
                }
                functionCount++;
                line(names, hex(owner), function.getName(), function.getCallingConventionName());
                Address start = null, previousEnd = null;
                int bytes = 0;
                var lengths = new StringBuilder();
                var instructions = listing.getInstructions(function.getBody(), true);
                while (instructions.hasNext()) {
                    Instruction inst = instructions.next();
                    Address at = inst.getAddress();
                    if (previousEnd == null || !previousEnd.next().equals(at)) {
                        if (start != null) {
                            span(spans, owner, start, lengths, bytes);
                        }
                        start = at;
                        bytes = 0;
                        lengths.setLength(0);
                    }
                    int size = inst.getLength();
                    if (size < 1 || size > 15) {
                        throw new IOException("Invalid x86 instruction size at " + at);
                    }
                    lengths.append(Character.forDigit(size, 16));
                    bytes += size;
                    previousEnd = inst.getMaxAddress();
                    instructionCount++;
                    instructionBytes += size;
                    var flow = inst.getFlowType();
                    var destinations = new TreeSet<Address>();
                    for (Reference ref : inst.getReferencesFrom()) {
                        Address dest = ref.getToAddress();
                        var type = ref.getReferenceType();
                        Function callee = manager.getFunctionAt(dest);
                        if (flow.isCall() && type.isCall() && callee != null && callee.hasNoReturn()) {
                            noReturn.put(at, "call");
                        }
                        if (flow.isComputed() && flow.isJump() && type.isJump() &&
                                listing.getInstructionAt(dest) != null) {
                            destinations.add(dest);
                        }
                    }
                    if (!destinations.isEmpty()) {
                        line(tables, hex(owner), hex(at), destinations.stream()
                                .map(ExportMontezumaCodeMap::hex).collect(Collectors.joining(",")));
                    } else if (flow.isComputed() && (flow.isJump() || flow.isCall())) {
                        line(missing, hex(owner), hex(at), flow.isCall() ? "call" : "jump");
                    }

                    var refs = currentProgram.getReferenceManager().getReferencesTo(at);
                    if (!at.equals(owner)) {
                        String kind = null;
                        while (refs.hasNext()) {
                            Reference ref = refs.next();
                            var type = ref.getReferenceType();
                            if (type.isData()) {
                                kind = "data";
                            } else if ((type.isCall() || type.isJump()) &&
                                    !function.getBody().contains(ref.getFromAddress())) {
                                kind = "branch";
                                break;
                            }
                        }
                        if (kind != null) {
                            entries.put(at, new String[]{hex(owner), kind});
                        }
                    }
                }
                if (start != null) {
                    span(spans, owner, start, lengths, bytes);
                }
            }
        }
        try (var out = Files.newBufferedWriter(output.resolve("entries.tsv"))) {
            line(out, "address", "owner", "kind");
            for (Map.Entry<Address, String[]> e : entries.entrySet()) {
                line(out, hex(e.getKey()), e.getValue()[0], e.getValue()[1]);
            }
        }
        try (var out = Files.newBufferedWriter(output.resolve("noreturn.tsv"))) {
            line(out, "address", "kind");
            for (Map.Entry<Address, String> e : noReturn.entrySet()) {
                line(out, hex(e.getKey()), e.getValue());
            }
        }
        if (functionCount == 0) {
            throw new IOException("No executable functions; run Ghidra analysis first");
        }
        try (var out = Files.newBufferedWriter(output.resolve("metadata.txt"))) {
            line(out, "format=recomp-code-map-v3");
            line(out, "status=complete");
            line(out, "program=" + currentProgram.getName());
            line(out, "executable_sha256=" + sha.toLowerCase(Locale.ROOT));
            line(out, "language=" + currentProgram.getLanguageID());
            line(out, "image_base=" + hex(currentProgram.getImageBase()));
            line(out, "functions=" + functionCount);
            line(out, "instructions=" + instructionCount);
            line(out, "instruction_bytes=" + instructionBytes);
        }
        println("Private code map: " + output + " (" + functionCount + " functions)");
    }
}
