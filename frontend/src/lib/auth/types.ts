export type UserStatus = "applicant" | "active" | "suspended" | "alumni" | "left";

/** GET /api/v1/me */
export type Me = {
  id: string;
  email: string;
  status: UserStatus;
  email_verified: boolean;
  otp_enabled: boolean;
  permissions: string[];
};
