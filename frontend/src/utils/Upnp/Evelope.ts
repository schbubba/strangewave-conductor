import { XmlWriter } from "../XmlWriter";

class Envelope {
    private static readonly tag: string = 's:Envelope'
    private static readonly attributes: { name: string, value: string }[] = [
        { name: 'xmlns:s', value: 'http://schemas.xmlsoap.org/soap/envelope/' },
        { name: 's:encodingStyle', value: 'http://schemas.xmlsoap.org/soap/encoding/' },
    ];

    public static writeElement(writer: XmlWriter): void {
        writer.startTag(Envelope.tag);
        Envelope.attributes.forEach(attribute => {
            writer.writeAttribute(attribute.name, attribute.value);
        });
    }
}

export default Envelope;