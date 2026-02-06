import { MediaItem } from "./MediaItem";

export interface DirectoryInfo {
    id: string;
    name: string;
    path: string;
    parent?: DirectoryInfo;
    items?: MediaItem[];
}