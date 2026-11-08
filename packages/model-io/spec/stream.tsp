namespace ModelIO;

@discriminator("type")
model KnownContentDelta {
  type: string;
}

model TextDelta extends KnownContentDelta {
  type: "text_delta";
  text: string;
}

model InputJsonDelta extends KnownContentDelta {
  type: "input_json_delta";
  partial_json: string;
}

model ThinkingDelta extends KnownContentDelta {
  type: "thinking_delta";
  thinking: string;
}

model SignatureDelta extends KnownContentDelta {
  type: "signature_delta";
  signature: string;
}

model CitationsDelta extends KnownContentDelta {
  type: "citations_delta";
  citation: Record<unknown>;
}

model DeltaUsage {
  input_tokens?: int64;
  output_tokens?: int64;
  cache_creation_input_tokens?: int64;
  cache_read_input_tokens?: int64;
  cache_creation?: CacheCreation;
  server_tool_use?: ServerToolUsage;
}

model MessageDeltaFields {
  stop_reason: StopReason | string | null;
  stop_sequence: string | null;
}

union ApiErrorType {
  "invalid_request_error",
  "authentication_error",
  "permission_error",
  "not_found_error",
  "request_too_large",
  "rate_limit_error",
  "api_error",
  "overloaded_error",
}

model ApiErrorBody {
  type: ApiErrorType | string;
  message: string;
}

@discriminator("type")
model ApiStreamEvent {
  type: string;
}

model MessageStartEvent extends ApiStreamEvent {
  type: "message_start";
  message: Message;
}

model ContentBlockStartEvent extends ApiStreamEvent {
  type: "content_block_start";
  index: int32;
  content_block: ContentBlock;
}

model ContentBlockDeltaEvent extends ApiStreamEvent {
  type: "content_block_delta";
  index: int32;
  delta: KnownContentDelta;
}

model ContentBlockStopEvent extends ApiStreamEvent {
  type: "content_block_stop";
  index: int32;
}

model MessageDeltaEvent extends ApiStreamEvent {
  type: "message_delta";
  delta: MessageDeltaFields;
  usage: DeltaUsage;
}

model MessageStopEvent extends ApiStreamEvent {
  type: "message_stop";
}

model PingEvent extends ApiStreamEvent {
  type: "ping";
}

model ErrorEvent extends ApiStreamEvent {
  type: "error";
  error: ApiErrorBody;
}
