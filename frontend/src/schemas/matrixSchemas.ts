import { z } from "zod";

export const matrixMetadataSchema
    = z.object({
        created_at: z.string(),
    });

export const matrixSchema
    = z.object({
        matrix_id: z.uuidv4(),
        name: z.string(),
        data: z.array(z.array(z.number())),
        metadata: matrixMetadataSchema,
    });

export type Matrix = z.infer<typeof matrixSchema>;









export const getMatricesResponseSchema
    = z.array(matrixSchema);




export const createMatrixRequestSchema
    = z.object({
        name: z.string(),
        data: z.string(),
    });

export type CreateMatrixRequest = z.infer<typeof createMatrixRequestSchema>;

export const createMatrixResponseSchema
    = z.object({
        matrix_id: z.uuidv4(),
        data: z.array(z.array(z.number())),
        metadata: matrixMetadataSchema,
    });



export const deleteMatrixRequestSchema
    = z.object({
        matrix_id: z.uuidv4(),
    });

export type DeleteMatrixRequest = z.infer<typeof deleteMatrixRequestSchema>;