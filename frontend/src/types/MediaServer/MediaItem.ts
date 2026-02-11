export interface MediaItem {
    id: string;
    uuid: string;
    transcoded: boolean;
    deviceUUID: string;
    parentId: string;
    title: string;
    isDirectory: boolean;
    thumbnailUrl: string;
    url: string;
    openInNewWindow: boolean;
    lastViewed: Date
    currentTime: number;
    contentType: string;
    mediaType: string;
    album: string;
    artist: string;
    genre: string;
    resumed: boolean;
}