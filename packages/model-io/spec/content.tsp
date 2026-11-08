namespace ModelIO;

union CacheTtl {
  "5m",
  "1h",
}

model CacheControl {
  type: "ephemeral";
  ttl?: CacheTtl;
}

union ImageMediaType {
  "image/jpeg",
  "image/png",
  "image/gif",
  "image/webp",
}

@discriminator("type")
model ImageSource {
  type: string;
}

model Base64ImageSource extends ImageSource {
  type: "base64";
  media_type: ImageMediaType;
  data: string;
}

model UrlImageSource extends ImageSource {
  type: "url";
  url: string;
}

model FileImageSource extends ImageSource {
  type: "file";
  file_id: string;
}

@discriminator("type")
model DocumentSource {
  type: string;
}

model Base64PdfSource extends DocumentSource {
  type: "base64";
  media_type: "application/pdf";
  data: string;
}

model PlainTextSource extends DocumentSource {
  type: "text";
  media_type: "text/plain";
  data: string;
}

model UrlPdfSource extends DocumentSource {
  type: "url";
  url: string;
}

model FileDocumentSource extends DocumentSource {
  type: "file";
  file_id: string;
}

model CitationsConfig {
  enabled: boolean;
}

@discriminator("type")
model KnownContentBlock {
  type: string;
}

model TextBlock extends KnownContentBlock {
  type: "text";
  text: string;
  citations?: Record<unknown>[];
  cache_control?: CacheControl;
}

model ImageBlock extends KnownContentBlock {
  type: "image";
  source: ImageSource;
  cache_control?: CacheControl;
}

model DocumentBlock extends KnownContentBlock {
  type: "document";
  source: DocumentSource;
  title?: string;
  context?: string;
  citations?: CitationsConfig;
  cache_control?: CacheControl;
}

model ToolUseBlock extends KnownContentBlock {
  type: "tool_use";
  id: string;
  name: string;
  input: Record<unknown>;
  cache_control?: CacheControl;
}

model ToolResultBlock extends KnownContentBlock {
  type: "tool_result";
  tool_use_id: string;
  content?: string | ToolResultContent[];
  is_error?: boolean;
  cache_control?: CacheControl;
}

model ThinkingBlock extends KnownContentBlock {
  type: "thinking";
  thinking: string;
  signature: string;
}

model RedactedThinkingBlock extends KnownContentBlock {
  type: "redacted_thinking";
  data: string;
}

model ServerToolUseBlock extends KnownContentBlock {
  type: "server_tool_use";
  id: string;
  name: string;
  input: Record<unknown>;
  cache_control?: CacheControl;
}

union ToolResultContent {
  TextBlock,
  ImageBlock,
  DocumentBlock,
}

model UnknownBlock {
  raw: Record<unknown>;
}

union ContentBlock {
  KnownContentBlock,
  UnknownBlock,
}
