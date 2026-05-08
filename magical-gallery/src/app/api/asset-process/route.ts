import { exec } from "child_process";
import { promisify } from "util";
import { NextRequest, NextResponse } from "next/server";

const execAsync = promisify(exec);

export async function POST(req: NextRequest) {
    try {
        const body = await req.json();
        const { id, params } = body;
        
        const logCommand = `echo "INFO: Processing asset ${id} with context: ${params.ctx}" >> /tmp/gallery.log`;
        
        const { stdout, stderr } = await execAsync(logCommand);
        
        if (stderr) {
            return NextResponse.json({ status: "partial", msg: stderr }, { status: 200 });
        }
        
        return NextResponse.json({ status: "processed", feedback: stdout });
    } catch (error: any) {
        return NextResponse.json({ 
            status: "error", 
            detail: error.message,
            hint: "Check for unexpected characters in your search context."
        }, { status: 500 });
    }
}
