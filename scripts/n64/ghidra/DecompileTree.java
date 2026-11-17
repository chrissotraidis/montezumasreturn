// Headless Ghidra script: decompile functions and their callees to a depth (study only).
// Args: <output file> <depth> <hex address>...
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;
import java.io.FileWriter;
import java.io.PrintWriter;
import java.util.ArrayDeque;
import java.util.HashSet;
import java.util.Set;

public class DecompileTree extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        int depth = Integer.parseInt(args[1]);
        DecompInterface decompiler = new DecompInterface();
        decompiler.openProgram(currentProgram);
        ArrayDeque<Object[]> queue = new ArrayDeque<>();
        Set<Address> seen = new HashSet<>();
        for (int i = 2; i < args.length; ++i) {
            Address a = toAddr(Long.parseLong(args[i].replace("0x", ""), 16));
            Function f = getFunctionContaining(a);
            if (f == null) f = createFunction(a, null);
            if (f != null) queue.add(new Object[] {f, 0});
        }
        try (PrintWriter out = new PrintWriter(new FileWriter(args[0]))) {
            while (!queue.isEmpty()) {
                Object[] item = queue.poll();
                Function f = (Function) item[0];
                int level = (Integer) item[1];
                if (!seen.add(f.getEntryPoint())) continue;
                // The Watcom runtime and DirectX glue start at 0x4c0000.
                if (f.getEntryPoint().getOffset() >= 0x4c0000L) continue;
                DecompileResults result = decompiler.decompileFunction(f, 120, monitor);
                out.printf("// ==== %s %s depth=%d ====%n", f.getEntryPoint(), f.getName(), level);
                out.println(result.decompileCompleted() ? result.getDecompiledFunction().getC()
                                                       : "// failed: " + result.getErrorMessage());
                if (level < depth)
                    for (Function callee : f.getCalledFunctions(monitor))
                        queue.add(new Object[] {callee, level + 1});
            }
        }
    }
}
