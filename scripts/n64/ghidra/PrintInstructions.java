// Print a bounded instruction range for a private behavior study.
// Args: ignored/private output path, hexadecimal address, decimal count.
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Instruction;
import java.io.FileWriter;
import java.io.PrintWriter;

public class PrintInstructions extends GhidraScript {
    public void run() throws Exception {
        String[] args=getScriptArgs();
        Address address=toAddr(Long.parseUnsignedLong(args[1],16));
        int count=Integer.parseInt(args[2]);
        if (count<1 || count>4096) throw new IllegalArgumentException("instruction count");
        try (PrintWriter out=new PrintWriter(new FileWriter(args[0]))) {
            Instruction instruction=getInstructionAt(address);
            if (instruction==null) instruction=getInstructionAfter(address);
            for (int i=0;i<count && instruction!=null;++i) {
                out.printf("%s %s%n",instruction.getAddress(),instruction);
                instruction=instruction.getNext();
            }
        }
    }
}
