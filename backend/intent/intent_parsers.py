from backend.api.api_context import ApiContext
from backend.dto.dnla_browse_response import DIDLLite, Envelope

from backend.media.media_registry import MediaRegistry

INTENT_PARSERS = {
    "browse_directory": lambda context, **args: parse_browse_response(context, **args),
    # Add more as needed
}

async def parse_browse_response(context: ApiContext, **args):
    media_registry = MediaRegistry(context.cache_dir)
    await media_registry.initialize()

    parameters = args.get("parameters", {})
    container_id = parameters.get("ObjectID", "0")
    xml = args.get("xml", "")


    envelope = Envelope.from_xml(xml)
    did_lite = DIDLLite.from_xml(envelope.body.browse_response.result)
    containers = []
    items = []

    for c in did_lite.container:
        container = {}
        container["id"] = str(c.id)
        container["name"] = c.title
        container["childCount"] = c.child_count
        container["parentId"] = c.parent_id
        containers.append(container)

    for c in did_lite.container:
        item = {}
        item["id"] = c.id
        item["parentId"] = c.parent_id
        item["title"] = c.title
        item["isDirectory"] = True
        item["thumbnailUrl"] = ""
        item["url"] = ""
        item["openInNewWindow"] = False
        items.append(item)

    for i in did_lite.item:
        thumbnail_url = i.thumbnail_url
        if thumbnail_url:
            image_id = await media_registry.get_image_id(thumbnail_url)
            tumbnail_url = f"{context.base_path}/devices/image/{image_id}"

        url = i.url
        if url:
            media_id = await media_registry.get_media_id(url, 
                                                         duration=i.duration,
                                                         size=i.size, 
                                                         container=i.content_type, 
                                                         video_codec=i.video_codec, 
                                                         audio_codec=i.audio_codec)
            url = f"{context.base_path}/devices/media/{media_id}"


        item = {}
        item["id"] = i.id
        item["uuid"] = media_id
        item["transcoded"] = _tanscoded(i.content_type)
        item["parentId"] = i.parent_id
        item["title"] = i.title
        item["mediaType"] = i.media_type
        item["isDirectory"] = False
        item["thumbnailUrl"] = tumbnail_url
        item["contentType"] = i.content_type
        item["url"] = url

        item["album"] = i.album
        item["artist"] = i.artist
        item["genre"] = i.genre
        item["openInNewWindow"] = context.media_open_external

        if i.content_type:
            items.append(item)

    container = {}
    container["id"] = container_id
    container["containers"] = containers
    container["items"] = items

    return container

def _tanscoded(content_type):
    transcode_types = [
        'video/x-matroska'
    ]

    return content_type in transcode_types