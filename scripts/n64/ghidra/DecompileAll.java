// Headless Ghidra script: decompile every function into one file (study only).
// Args: <output file>
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.Function;
import java.io.FileWriter;
import java.io.PrintWriter;

public class DecompileAll extends GhidraScript {
    @Override
    public void run() throws Exception {
        DecompInterface decompiler = new DecompInterface();
        decompiler.openProgram(currentProgram);
        try (PrintWriter out = new PrintWriter(new FileWriter(getScriptArgs()[0]))) {
            for (Function function : currentProgram.getFunctionManager().getFunctions(true)) {
                DecompileResults result = decompiler.decompileFunction(function, 60, monitor);
                out.printf("// ==== %s %s ====%n", function.getEntryPoint(), function.getName());
                out.println(result.decompileCompleted() ? result.getDecompiledFunction().getC()
                                                       : "// failed: " + result.getErrorMessage());
            }
        }
    }
}
