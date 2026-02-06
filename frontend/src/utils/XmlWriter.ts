export class XmlWriter {
    private xml: string = '';
    private xmlHeader: string = `<?xml version="1.0" encoding="utf-8"?>`;
    
    private newLine: string = '\n';
    private tab: string = '\t';
    
    private indent: number = -1;
    private openTags: string[] = [];
    private tagOpen: boolean = false;  // Track whether a tag is still open for attributes
    
    private shouldIndent: boolean = true;

    constructor() {
        this.writeLine(this.xmlHeader);
    }

    public startTag(tag: string) {
        if (this.tagOpen) {
            this.writeLine('>');  // Close the previous open tag
        }

        this.openTags.push(tag);
        this.indent++;
        this.writeIndent();
        this.write(`<${tag}`);
        this.tagOpen = true;  // Set flag to indicate the tag is still open for attributes
    }

    public endTag() {
        const tag = this.openTags.pop();

        if (this.tagOpen) {
            this.writeLine(`></${tag}>`);  // Changed from ' />' to '></{tag}>'
        } else {
            this.writeIndent();
            this.writeLine(`</${tag}>`);
        }

        this.tagOpen = false;
        this.indent--;
        this.shouldIndent = true;
    }

    public writeAttribute(name: string, value: string) {
        if (this.tagOpen) {
            this.write(` ${name}="${this.escapeXml(value)}"`);  // Write attributes inside the open tag
        }
    }

    public writeText(value: string) {
        if (this.tagOpen) {
            this.write('>');  // Close the tag before adding text content
            this.tagOpen = false;  // Mark tag as closed
            this.shouldIndent = false;
        }
        this.write(this.escapeXml(value));  // Write escaped text content inside the tag
    }

    public toXml(): string {
        this.closeDocument();
        return this.xml;
    }

    private closeDocument() {
        if (this.tagOpen) {
            this.writeLine('>');  // Close any remaining open tag
        }
        while (this.openTags.length > 0) {
            this.endTag();  // Close any remaining open tags
        }
    }

    private write(value: string) {
        this.xml += value;
    }

    private writeLine(value: string) {
        this.write(value);
        this.write(this.newLine);
    }

    private writeIndent() {
        if(!this.shouldIndent)
            return;
        for (let i = 0; i < this.indent; i++) {
            this.write(this.tab);
        }
    }

    private escapeXml(value: string): string {
        return value
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&apos;');
    }
}