// Inspect instruction operands for private behavior studies. No game data here.
// Args: output file, hexadecimal operands...
import ghidra.app.script.GhidraScript;
import ghidra.program.model.listing.Instruction;
import ghidra.program.model.listing.InstructionIterator;
import ghidra.program.model.listing.Function;
import ghidra.program.model.scalar.Scalar;
import ghidra.program.model.address.Address;
import java.io.FileWriter;
import java.io.PrintWriter;
import java.util.HashSet;
import java.util.Set;

public class FindScalarRefs extends GhidraScript {
    public void run() throws Exception {
        String[] args = getScriptArgs();
        Set<Long> values = new HashSet<>();
        for (int i = 1; i < args.length; ++i) values.add(Long.parseUnsignedLong(args[i], 16));
        try (PrintWriter out = new PrintWriter(new FileWriter(args[0]))) {
            InstructionIterator instructions = currentProgram.getListing().getInstructions(true);
            while (instructions.hasNext()) {
                Instruction instruction = instructions.next();
                for (int i = 0; i < instruction.getNumOperands(); ++i) {
                    for (Object operand : instruction.getOpObjects(i)) {
                        Long value = null;
                        if (operand instanceof Scalar) value = ((Scalar)operand).getUnsignedValue();
                        if (operand instanceof Address) value = ((Address)operand).getOffset();
                        if (value == null || !values.contains(value)) continue;
                        Function f = getFunctionContaining(instruction.getAddress());
                        out.printf("%s %s in %s%n", instruction.getAddress(), instruction,
                            f == null ? "?" : f.getEntryPoint() + " " + f.getName());
                    }
                }
            }
        }
    }
}
