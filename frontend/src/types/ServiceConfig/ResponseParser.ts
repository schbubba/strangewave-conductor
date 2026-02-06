import { Fields } from "./Fields";


export class ResponseParser {
  type: 'xml' | 'json' | string = '';
  usesFlatFileSystem?: boolean;
  resultPath?: string;
  itemPath?: string;
  containerPath?: string;
  fields: Fields = {};
  isDirectoryValue: string = '';
  thumbnailProtocolInfo?: string[];
  mediaProtocolInfo?: string[];
  urlTemplate?: string;
  rootFolderId?: string;
}
