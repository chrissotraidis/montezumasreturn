// Headless Ghidra script: list functions that reference strings containing a word.
// Args: <output file> <word>...
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.Data;
import ghidra.program.model.listing.DataIterator;
import ghidra.program.model.listing.Function;
import ghidra.program.model.symbol.Reference;
import java.io.FileWriter;
import java.io.PrintWriter;

public class FindStringRefs extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        try (PrintWriter out = new PrintWriter(new FileWriter(args[0]))) {
            DataIterator it = currentProgram.getListing().getDefinedData(true);
            while (it.hasNext()) {
                Data data = it.next();
                if (!data.hasStringValue()) continue;
                String value = String.valueOf(data.getValue());
                for (int i = 1; i < args.length; ++i) {
                    if (!value.toLowerCase().contains(args[i].toLowerCase())) continue;
                    out.printf("%s \"%s\"%n", data.getAddress(), value);
                    for (Reference ref : getReferencesTo(data.getAddress())) {
                        Function f = getFunctionContaining(ref.getFromAddress());
                        out.printf("    from %s in %s%n", ref.getFromAddress(),
                                   f == null ? "?" : f.getEntryPoint() + " " + f.getName());
                    }
                }
            }
        }
    }
}
