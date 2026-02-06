import { XmlWriter } from './XmlWriter';
import { ServiceConfig } from '../types/ServiceConfig/ServiceConfig';

export class SoapRequestBuilder {
    private static readonly DEFAULT_SOAP_ACTION = 'urn:schemas-upnp-org:service:ContentDirectory:1#Browse';

    public static getHeaders(config?: ServiceConfig): Record<string, string> {
        const soapAction = config?.browseRequest?.soapAction || this.DEFAULT_SOAP_ACTION;
        return {
            'Content-Type': 'text/xml; charset=utf-8',
            'SOAPAction': `"${soapAction}"`
        };
    }

    public static buildBrowseRequest(
        itemId: string, 
        browseFlag: string = 'BrowseDirectChildren', 
        config?: ServiceConfig,
        filter: string = '*', 
        startingIndex: string = '0', 
        requestedCount: string = '0'
    ): string {
        if (config?.browseRequest?.template) {
            return this.buildFromTemplate(config.browseRequest.template, itemId, browseFlag, filter, startingIndex, requestedCount);
        } else {
            return this.buildDefaultRequest(itemId, browseFlag, filter, startingIndex, requestedCount);
        }
    }

    private static buildFromTemplate(
        template: string,
        itemId: string,
        browseFlag: string,
        filter: string,
        startingIndex: string,
        requestedCount: string
    ): string {
        return template
            .replace('{0}', itemId)
            .replace('{1}', browseFlag)
            .replace('{2}', filter)
            .replace('{3}', startingIndex)
            .replace('{4}', requestedCount);
    }

    private static buildDefaultRequest(
        itemId: string,
        browseFlag: string,
        filter: string,
        startingIndex: string,
        requestedCount: string
    ): string {
        const writer = new XmlWriter();
        
        writer.startTag('s:Envelope');
        writer.writeAttribute('xmlns:s', 'http://schemas.xmlsoap.org/soap/envelope/');
        writer.writeAttribute('s:encodingStyle', 'http://schemas.xmlsoap.org/soap/encoding/');

        writer.startTag('s:Body');

        writer.startTag('u:Browse');
        writer.writeAttribute('xmlns:u', 'urn:schemas-upnp-org:service:ContentDirectory:1');

        writer.startTag('ObjectID');
        writer.writeText(itemId);
        writer.endTag();

        writer.startTag('BrowseFlag');
        writer.writeText(browseFlag);
        writer.endTag();

        writer.startTag('Filter');
        writer.writeText(filter);
        writer.endTag();

        writer.startTag('StartingIndex');
        writer.writeText(startingIndex);
        writer.endTag();

        writer.startTag('RequestedCount');
        writer.writeText(requestedCount);
        writer.endTag();

        writer.startTag('SortCriteria');
        writer.endTag();

        writer.endTag(); // u:Browse
        writer.endTag(); // s:Body
        writer.endTag(); // s:Envelope

        return writer.toXml();
    }
}