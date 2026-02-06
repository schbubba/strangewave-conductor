import { EventIdentifier } from "./EventIdentifier";
import { TokenExtraction } from "./TokenExtraction";


export interface ResponseHandling {
  type: 'json' | 'xml' | 'plainText' | string;
  eventIdentifier: EventIdentifier;
  tokenExtraction: TokenExtraction;
}
