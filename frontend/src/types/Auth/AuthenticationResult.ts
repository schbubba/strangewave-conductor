export interface AuthenticationResult {
  success: boolean;
  token?: string | undefined;
  refreshToken?: string | undefined;
  error?: string;
}
