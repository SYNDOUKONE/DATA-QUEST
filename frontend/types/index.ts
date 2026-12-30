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
