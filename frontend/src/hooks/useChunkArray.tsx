
export function useChunkArray<T>(items: T[] | undefined, chunkSize: number): T[][] {
    if (items == undefined) {
        return []
    }
    if (chunkSize <=0) {
        throw new Error("chunkSize must be greater than 0")
    }

    const chunks: T[][] = []

    for (let i =0; i < items.length; i += chunkSize) {
        chunks.push(items.slice(i, i + chunkSize))
    }

    return chunks
}