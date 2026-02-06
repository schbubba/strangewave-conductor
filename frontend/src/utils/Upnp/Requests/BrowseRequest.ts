import { XmlWriter } from "../../XmlWriter";
import Body from "../Body";
import Envelope from "../Evelope";

class BrowseRequest {    
    private static readonly tag: string = 'u:Browse'
    private static soapAction = 'urn:schemas-upnp-org:service:ContentDirectory:1#Browse';
    private static readonly attributes: { name: string, value: string }[] = [
        { name: 'xmlns:u', value: 'urn:schemas-upnp-org:service:ContentDirectory:1' }
    ];
    
    public static Headers = {
        'Content-Type': 'text/xml; charset=utf-8',
        'SOAPAction': `"${BrowseRequest.soapAction}"`
      };

    public static writeElement(writer: XmlWriter) {
        Envelope.writeElement(writer);
        Body.writeElement(writer);
        writer.startTag(BrowseRequest.tag);
        BrowseRequest.attributes.forEach(attribute => {
            writer.writeAttribute(attribute.name, attribute.value);
        });
    }

    public static writeContents(writer: XmlWriter, 
        browsFlags: BrowsFlags,
        objectId: string, 
        filter: string, 
        startingIndex: string, 
        requestCount: string) {

        writer.startTag('ObjectID');
        writer.writeText(objectId);
        writer.endTag();

        writer.startTag('BrowseFlag');
        writer.writeText(browsFlags);
        writer.endTag();

        writer.startTag('Filter');
        writer.writeText(filter);
        writer.endTag();

        writer.startTag('StartingIndex');
        writer.writeText(startingIndex);
        writer.endTag();

        writer.startTag('RequestedCount');
        writer.writeText(requestCount);
        writer.endTag();

        writer.startTag('SortCriteria');
        writer.endTag();
    }
}

export enum BrowsFlags {
    BrowseMetadata = 'BrowseMetadata',
}

export default BrowseRequest;