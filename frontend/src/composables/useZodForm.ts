import { useForm } from 'vee-validate';
import type { z } from 'zod';

// Bridges a zod object schema into a vee-validate validation schema without
// requiring the extra @vee-validate/zod package.
export function useZodForm<T extends z.ZodRawShape>(schema: z.ZodObject<T>) {
  const validationSchema = Object.fromEntries(
    Object.keys(schema.shape).map((key) => [
      key,
      (value: unknown) => {
        const field = schema.shape[key as keyof T];
        const result = field.safeParse(value);
        return result.success ? true : (result.error.issues[0]?.message ?? 'Invalid value');
      },
    ]),
  );

  return useForm<z.infer<z.ZodObject<T>>>({ validationSchema });
}
