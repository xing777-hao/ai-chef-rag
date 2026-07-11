export type MessageRole = "user" | "assistant";
export type SourceType = "local" | "web";
export type Confidence = "high" | "medium" | "low";

export interface IngredientItem {
  name: string;
  amount_hint?: string | null;
  confidence: Confidence;
}

export interface IngredientDetection {
  ingredients: IngredientItem[];
  notes: string[];
  needs_confirmation: boolean;
}

export interface SourceReference {
  id: string;
  source_type: SourceType;
  title: string;
  reference: string;
  relevance?: number | null;
}

export interface RecipeIngredient {
  name: string;
  amount?: string | null;
}

export interface RecipeStep {
  order: number;
  instruction: string;
  duration_minutes?: number | null;
}

export interface RecipeOption {
  title: string;
  summary: string;
  difficulty: string;
  cooking_time_minutes?: number | null;
  servings?: number | null;
  match_reasons: string[];
  ingredients: RecipeIngredient[];
  steps: RecipeStep[];
  source_ids: string[];
}

export interface ChefResponse {
  summary: string;
  identified_ingredients: string[];
  recipes: RecipeOption[];
  sources: SourceReference[];
  safety_notes: string[];
  needs_confirmation: boolean;
  confirmation_question?: string | null;
}

export interface Message {
  id: string;
  role: MessageRole;
  content: string;
  imageUrl?: string;
  result?: ChefResponse;
  timestamp: number;
  loading?: boolean;
  error?: boolean;
}

export interface ConversationThread {
  thread_id: string;
  title: string;
  last_message: string;
  created_at: string;
  updated_at: string;
}

export interface CookingPreferences {
  maxMinutes: number | null;
  servings: number;
  tags: string[];
}

export type RetrievalStage =
  | "uploading"
  | "identifying"
  | "analyzing"
  | "retrieving_local"
  | "searching_web"
  | "composing";

export type StreamEvent =
  | {
      type: "status";
      stage: RetrievalStage;
      label: string;
    }
  | {
      type: "sources";
      items: SourceReference[];
    }
  | {
      type: "result";
      data: ChefResponse;
    }
  | {
      type: "error";
      message: string;
      detail?: string;
    }
  | {
      type: "done";
    };

export interface StreamChatRequest {
  message: string;
  imageUrl?: string;
  threadId: string;
  confirmedIngredients?: string[];
}
