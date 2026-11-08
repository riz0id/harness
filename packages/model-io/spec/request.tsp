namespace ModelIO;

union Role {
  "user",
  "assistant",
}

model MessageParam {
  role: Role;
  content: string | ContentBlock[];
}

model Tool {
  name: string;
  description?: string;
  input_schema: Record<unknown>;
  cache_control?: CacheControl;
}

@discriminator("type")
model ToolChoice {
  type: string;
}

model ToolChoiceAuto extends ToolChoice {
  type: "auto";
  disable_parallel_tool_use?: boolean;
}

model ToolChoiceAny extends ToolChoice {
  type: "any";
  disable_parallel_tool_use?: boolean;
}

model ToolChoiceTool extends ToolChoice {
  type: "tool";
  name: string;
  disable_parallel_tool_use?: boolean;
}

model ToolChoiceNone extends ToolChoice {
  type: "none";
}

union ThinkingDisplay {
  "summarized",
  "omitted",
  "updates",
}

@discriminator("type")
model ThinkingConfig {
  type: string;
}

model ThinkingAdaptive extends ThinkingConfig {
  type: "adaptive";
  display?: ThinkingDisplay;
}

model ThinkingEnabled extends ThinkingConfig {
  type: "enabled";
  budget_tokens: int64;
  display?: ThinkingDisplay;
}

model ThinkingDisabled extends ThinkingConfig {
  type: "disabled";
}

model ThinkingBetweenTools extends ThinkingConfig {
  type: "between_tools";
}

model Metadata {
  user_id?: string;
}

model MessagesRequest {
  system?: string | TextBlock[];
  messages: MessageParam[];
  tools?: Tool[];
  tool_choice?: ToolChoice;
  stop_sequences?: string[];
  temperature?: float64;
  thinking?: ThinkingConfig;
  metadata?: Metadata;
  extras?: Record<unknown>;
}
