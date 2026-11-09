// Export decompilation and references for selected addresses into a private file.
// @category Montezuma

import ghidra.app.decompiler.DecompInterface;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;

import java.io.BufferedWriter;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.TreeSet;

public class InspectMontezuma extends GhidraScript {
    @Override
    protected void run() throws Exception {
        String[] args = getScriptArgs();
        if (args.length < 2) {
            throw new IllegalArgumentException("Usage: InspectMontezuma.java NEW_OUTPUT_FILE HEX_ADDRESS ...");
        }
        DecompInterface decompiler = new DecompInterface();
        if (!decompiler.openProgram(currentProgram)) {
            throw new IllegalStateException("Could not initialize decompiler");
        }
        try (BufferedWriter out = Files.newBufferedWriter(Path.of(args[0]),
                StandardOpenOption.CREATE_NEW, StandardOpenOption.WRITE)) {
            var manager = currentProgram.getFunctionManager();
            var refs = currentProgram.getReferenceManager();
            var listing = currentProgram.getListing();
            var functions = new TreeSet<Function>((a, b) -> a.getEntryPoint().compareTo(b.getEntryPoint()));
            for (int n = 1; n < args.length; n++) {
                Address target = toAddr(Long.parseUnsignedLong(args[n].replaceFirst("^0x", ""), 16));
                out.write("\nADDRESS " + target + " " + listing.getCodeUnitContaining(target) + "\n");
                var references = refs.getReferencesTo(target);
                while (references.hasNext()) {
                    var ref = references.next();
                    Function caller = manager.getFunctionContaining(ref.getFromAddress());
                    out.write("  from " + ref.getFromAddress() + " " + ref.getReferenceType() +
                            " " + (caller == null ? "unowned" : caller.getName()) + "\n");
                    if (caller != null && manager.getFunctionAt(target) == null) {
                        functions.add(caller);
                    }
                }
                Function selected = manager.getFunctionContaining(target);
                if (selected != null) {
                    functions.add(selected);
                }
            }
            for (Function function : functions) {
                monitor.checkCancelled();
                out.write("\nFUNCTION " + function.getEntryPoint() + " " + function.getName() +
                        " convention=" + function.getCallingConventionName() + "\n");
                var instructions = listing.getInstructions(function.getBody(), true);
                while (instructions.hasNext()) {
                    var inst = instructions.next();
                    if (inst.getFlowType().isCall()) {
                        out.write("  " + inst.getAddress() + " " + inst + "\n");
                    }
                }
                var result = decompiler.decompileFunction(function, 20, monitor);
                if (result.decompileCompleted()) {
                    out.write(result.getDecompiledFunction().getC());
                } else {
                    out.write("ERROR: " + result.getErrorMessage() + "\n");
                }
            }
        } finally {
            decompiler.dispose();
        }
    }
}
