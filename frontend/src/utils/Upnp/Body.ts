import { XmlWriter } from "../XmlWriter";

class Body {    
    private static readonly tag: string = 's:Body'
    private static readonly attributes: { name: string, value: string }[] = [];
    
    public static writeElement(writer: XmlWriter) {
        writer.startTag(Body.tag);
        Body.attributes.forEach(attribute => {
            writer.writeAttribute(attribute.name, attribute.value);
        });
    }
}

export default Body;