namespace ModelIO;

union StopReason {
  "end_turn",
  "tool_use",
  "stop_sequence",
  "max_tokens",
  "pause_turn",
  "refusal",
  "model_context_window_exceeded",
}

model CacheCreation {
  ephemeral_5m_input_tokens: int64;
  ephemeral_1h_input_tokens: int64;
}

model ServerToolUsage {
  web_search_requests?: int64;
  web_fetch_requests?: int64;
}

model Usage {
  input_tokens: int64;
  output_tokens: int64;
  cache_creation_input_tokens?: int64;
  cache_read_input_tokens?: int64;
  cache_creation?: CacheCreation;
  server_tool_use?: ServerToolUsage;
}

model Message {
  id: string;
  `model`: string;
  role: "assistant";
  content: ContentBlock[];
  stop_reason: StopReason | string | null;
  stop_sequence: string | null;
  usage: Usage;
}
