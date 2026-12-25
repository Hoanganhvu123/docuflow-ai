import { z } from "zod";

export const authSessionSchema = z.object({
  accessToken: z.string(),
  user: z.object({
    id: z.string(),
    email: z.string(),
    profile: z
      .object({
        name: z.string().optional(),
      })
      .nullable()
      .optional(),
  }),
});

export type AuthSession = z.infer<typeof authSessionSchema>;
