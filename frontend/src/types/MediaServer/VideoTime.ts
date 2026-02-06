export interface VideoTime {
    deviceUUID: string;
    itemId: string
    containerId: string
    time: number
    title: string
    thumbnailUrl: string
    lastViewed: Date | undefined;
}