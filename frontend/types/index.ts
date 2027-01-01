export type Language = "fr" | "en";

export type AvatarStyle = "funny" | "serious" | "silly";
export type AvatarFace = "smile" | "neutral" | "wink" | "surprised" | "sleepy" | "cool";
export type AvatarColor = "violet" | "blue" | "green" | "orange" | "pink" | "red" | "cyan" | "yellow" | "slate";
export type AvatarAccessory = "none" | "glasses" | "hat" | "headphones" | "crown" | "scarf" | "backpack" | "star";

export type Avatar = {
  style: AvatarStyle;
  face: AvatarFace;
  color: AvatarColor;
  accessory: AvatarAccessory;
};

export type User = {
  id: number;
  email: string;
  username: string;
  is_active: boolean;
  role: "student" | "instructor" | "administrator" | "super_admin";
  language: Language;
  avatar?: Avatar;
  created_at: string;
};

export type UserCredentials = {
  email: string;
  password: string;
};

export type RegisterCredentials = UserCredentials & {
  username: string;
};

export type LoginResponse = {
  access_token: string;
  token_type: string;
  user: User;
};

export type ContentBlock = {
  type: "heading" | "paragraph" | "code";
  text: string;
  language?: string | null;
};

export type LearningPathSummary = {
  id: number;
  slug: string;
  title: string;
  description: string;
  level: string;
  lesson_count: number;
  completed_count: number;
};

export type SchoolWithPaths = {
  id: number;
  slug: string;
  name: string;
  description: string;
  position: number;
  learning_paths: LearningPathSummary[];
};

export type LessonSummary = {
  id: number;
  slug: string;
  title: string;
  position: number;
  xp_reward: number;
  completed: boolean;
  is_unlocked: boolean;
  locked_reason: string | null;
};

export type ModuleRead = {
  id: number;
  title: string;
  description: string;
  position: number;
  lessons: LessonSummary[];
};

export type CourseRead = {
  id: number;
  slug: string;
  title: string;
  description: string;
  position: number;
  modules: ModuleRead[];
};

export type LearningPathDetail = {
  id: number;
  slug: string;
  title: string;
  description: string;
  level: string;
  school_name: string;
  lesson_count: number;
  completed_count: number;
  courses: CourseRead[];
};

export type ExercisePublic = {
  id: number;
  kind: string;
  prompt: string;
  options: string[] | null;
  position: number;
  xp_reward: number;
};

export type LessonDetail = {
  id: number;
  slug: string;
  title: string;
  content: ContentBlock[];
  xp_reward: number;
  completed: boolean;
  exercises: ExercisePublic[];
};

export type ExerciseResult = {
  exercise_id: number;
  is_correct: boolean;
  explanation: string;
  correct_answer: string;
  xp_awarded: number;
  total_xp: number;
  lesson_completion?: LessonCompleteResult | null;
};

export type LessonCompleteResult = {
  lesson_id: number;
  completed: boolean;
  xp_awarded: number;
  total_xp: number;
  completed_lessons: number;
};

export type ProgressSummary = {
  total_xp: number;
  completed_lessons: number;
  total_lessons: number;
  completion_rate: number;
  last_completed_at: string | null;
};

export type LevelInfo = {
  level: number;
  name: string;
  current_xp: number;
  next_level_xp: number | null;
  progress_rate: number;
};

export type BadgeRead = {
  id: number;
  slug: string;
  name: string;
  description: string;
  icon: string;
  awarded: boolean;
  awarded_at: string | null;
};

export type GamificationSummary = {
  total_xp: number;
  level: LevelInfo;
  current_streak: number;
  longest_streak: number;
  hearts: number;
  gems: number;
  is_listed: boolean;
  timezone: string;
  badges: BadgeRead[];
};

export type ChallengeRead = {
  id: number;
  slug: string;
  title: string;
  description: string;
  xp_reward: number;
  gems_reward: number;
  claimed: boolean;
};

export type ChallengeClaimResult = {
  challenge_id: number;
  claimed: boolean;
  xp_awarded: number;
  gems_awarded: number;
  total_xp: number;
  total_gems: number;
};

export type LeaderboardEntry = {
  rank: number;
  user_id: number;
  username: string;
  avatar: Avatar;
  total_xp: number;
};

export type LeaderboardResponse = {
  period: string;
  entries: LeaderboardEntry[];
};

export type HeartRecoveryResult = {
  hearts: number;
  gems: number;
  recovered: boolean;
};

export type FriendRead = {
  id: number;
  username: string;
  avatar: Avatar;
  status: "pending" | "accepted";
  direction: "incoming" | "outgoing" | "accepted";
  added: boolean;
};

export type AIUsageTokens = {
  prompt_tokens: number;
  completion_tokens: number;
  total_tokens: number;
};

export type AIStatus = {
  configured: boolean;
  model: string;
  key_source: "request" | "account" | "server" | "none";
  language: Language;
};

export type AIQuotaInfo = {
  daily_requests_used: number;
  daily_requests_limit: number;
  daily_tokens_used: number;
  daily_tokens_limit: number;
  per_minute_requests_used: number;
  per_minute_requests_limit: number;
};

export type TutorResponse = {
  answer: string;
  conversation_id: number;
  usage: AIUsageTokens;
  quota: AIQuotaInfo;
};

export type HintResponse = {
  hint: string;
  usage: AIUsageTokens;
  quota: AIQuotaInfo;
};

export type GeneratedExercise = {
  kind: "single_choice" | "true_false" | "fill_blank";
  prompt: string;
  options: string[] | null;
  correct_answer: string;
  explanation: string;
};

export type ExerciseGenerationResponse = {
  exercises: GeneratedExercise[];
  saved_exercise_ids: number[];
  saved: boolean;
  usage: AIUsageTokens;
  quota: AIQuotaInfo;
};

export type PlanRead = {
  id: number;
  slug: string;
  name: string;
  description: string;
  price_amount: number;
  currency: string;
  billing_interval: string;
  features: string[];
  ai_daily_request_quota: number | null;
  ai_daily_token_quota: number | null;
};

export type BillingEntry = {
  id: number;
  provider_payment_id: string;
  status: string;
  amount: number;
  currency: string;
  created_at: string;
};

export type SubscriptionStatus = {
  plan: PlanRead;
  status: string;
  is_premium: boolean;
  current_period_end: string | null;
  cancel_at_period_end: boolean;
  billing_history: BillingEntry[];
};

export type CheckoutResponse = {
  provider: string;
  payment_id: string;
  checkout_url: string;
};

export type SubscriptionActionResponse = {
  status: string;
  cancel_at_period_end: boolean;
  current_period_end: string | null;
};

export type RoleName = "student" | "instructor" | "administrator" | "super_admin";

export type AdminUser = {
  id: number;
  email: string;
  username: string;
  role: RoleName;
  is_active: boolean;
  created_at: string;
};

export type AdminAIKeyStatus = {
  user_id: number;
  username: string;
  configured: boolean;
  updated_at: string | null;
};

export type AdminOverview = {
  users_count: number;
  schools_count: number;
  lessons_count: number;
  active_subscriptions: number;
  ai_tokens_used: number;
  open_reports: number;
};

export type AdminSchool = {
  id: number;
  slug: string;
  name: string;
  description: string;
  position: number;
};

export type AdminAnnouncement = {
  id: number;
  title: string;
  content: string;
  is_published: boolean;
  created_at: string;
};

export type AuditLogEntry = {
  id: number;
  user_id: number | null;
  username: string | null;
  action: string;
  entity_type: string;
  entity_id: string | null;
  details: Record<string, unknown> | null;
  created_at: string;
};

export type AdminAIUsage = {
  id: number;
  username: string;
  provider: string;
  model: string;
  endpoint: string;
  total_tokens: number;
  created_at: string;
};

export type AdminSubscription = {
  id: number;
  username: string;
  plan_name: string;
  status: string;
  current_period_end: string;
};

export type AdminReport = {
  id: number;
  username: string;
  reason: string;
  status: "open" | "reviewed" | "closed";
  created_at: string;
};

export type CodeExecutionStatus = {
  enabled: boolean;
  docker_required: boolean;
  message: string;
};

export type ExecutionResult = {
  exit_code: number;
  stdout: string;
  stderr: string;
  duration_ms: number;
};

export type ProjectRead = {
  id: number;
  slug: string;
  title: string;
  description: string;
  school_name: string;
  module_ids: number[];
  required_modules: string[];
  is_unlocked: boolean;
  locked_reason: string | null;
  objectives: string[];
  prerequisites: string[];
  dataset: Record<string, unknown>;
  instructions: string;
  deliverables: string[];
  rubric: Record<string, number>;
};

export type ProjectSubmissionRead = {
  id: number;
  project_id: number;
  content: string;
  status: string;
  submitted_at: string;
  reviewed_at: string | null;
};

export type AssessmentQuestionPublic = {
  id: string;
  prompt: string;
  options: string[] | null;
};

export type AssessmentRead = {
  id: number;
  learning_path_id: number;
  title: string;
  description: string;
  passing_score: number;
  questions: AssessmentQuestionPublic[];
};

export type AssessmentAttemptResult = {
  assessment_id: number;
  score: number;
  passed: boolean;
  corrections: Array<{ id: string; is_correct: boolean; correct_answer: string; explanation: string }>;
};

export type CertificateRead = {
  id: number;
  certificate_uid: string;
  learning_path_title: string;
  learner_name: string;
  issued_at: string;
  verification_url: string;
};
