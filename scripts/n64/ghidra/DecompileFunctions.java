// Headless Ghidra script: decompile functions to a text file for behavior study.
// Args: <output file> <hex address>...  The output is derived from the original
// executable; keep it under local/ and never copy it into n64/.
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;
import java.io.FileWriter;
import java.io.PrintWriter;

public class DecompileFunctions extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        DecompInterface decompiler = new DecompInterface();
        decompiler.openProgram(currentProgram);
        try (PrintWriter out = new PrintWriter(new FileWriter(args[0]))) {
            for (int i = 1; i < args.length; ++i) {
                Address address = toAddr(Long.parseLong(args[i].replace("0x", ""), 16));
                Function function = getFunctionContaining(address);
                if (function == null) {
                    function = createFunction(address, null);
                }
                if (function == null) {
                    out.printf("// %s: no function%n%n", args[i]);
                    continue;
                }
                DecompileResults result = decompiler.decompileFunction(function, 120, monitor);
                out.printf("// ==== %s %s ====%n", function.getEntryPoint(), function.getName());
                out.println(result.decompileCompleted() ? result.getDecompiledFunction().getC()
                                                       : "// failed: " + result.getErrorMessage());
            }
        }
    }
}
