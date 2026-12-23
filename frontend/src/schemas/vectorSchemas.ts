import { z } from "zod";

export const vectorMetadataSchema
    = z.object({
        created_at: z.string(),
    });

export const vectorSchema
    = z.object({
        vector_id: z.uuid(),
        name: z.string(),
        data: z.array(z.number()),
        metadata: vectorMetadataSchema,
    });

export type Vector = z.infer<typeof vectorSchema>;









export const getVectorsResponseSchema
    = z.array(vectorSchema);




export const createVectorRequestSchema
    = z.object({
        name: z.string(),
        data: z.string(),
    });

export type CreateVectorRequest = z.infer<typeof createVectorRequestSchema>;

export const createVectorResponseSchema
    = z.object({
        vector_id: z.uuid(),
        data: z.array(z.number()),
        metadata: vectorMetadataSchema,
    });



export const deleteVectorRequestSchema
    = z.object({
        vector_id: z.uuid(),
    });

export type DeleteVectorRequest = z.infer<typeof deleteVectorRequestSchema>;