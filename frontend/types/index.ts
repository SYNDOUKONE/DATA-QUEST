export type User = {
  id: number;
  email: string;
  username: string;
  is_active: boolean;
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
