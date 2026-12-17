import { z } from "zod";

export const datasetVariableSchema
    = z.object({
        id: z.uuidv4(),
        name: z.string(),
        type: z.string(),
    });

export const datasetMetadataSchema
    = z.object({
        filename: z.string(),
        format: z.string(),

        observations: z.number(),
        deleted_observations: z.number(),
        missing_values: z.number(),
        variables: z.array(datasetVariableSchema),

        created_at: z.string(),
    });

export const datasetSchema
    = z.object({
        dataset_id: z.uuidv4(),
        title: z.string(),
        metadata: datasetMetadataSchema,
    });

export type Dataset = z.infer<typeof datasetSchema>;






export const getDatasetsResponseSchema
    = z.array(datasetSchema);




export const uploadDatasetRequestSchema
    = z.object({
        dataset_file: z
            .instanceof(File)
            .refine(
                (file) => {
                    const allowedExtensions = [".csv", ".xls", "xlsx"];
                    return allowedExtensions.some(ext =>
                        file.name.toLowerCase().endsWith(ext)
                    )
                }
            ),

        title: z.string(),
    });

export type UploadDatasetRequest = z.infer<typeof uploadDatasetRequestSchema>;

export const uploadDatasetResponseSchema
    = datasetSchema.omit({ title: true });




export const updateDatasetVariableRequestSchema
    = z.object({
        dataset_id: z.uuidv4(),
        variable_id: z.uuidv4(),
        type: z.union([
            z.literal('identifier'),
            z.literal('numerical'),
            z.literal('categorical'),
        ]),
    });

export type UpdateDatasetVariableRequest = z.infer<typeof updateDatasetVariableRequestSchema>;

export const updateDatasetVariableResponseSchema
    = z.object({
        dataset_id: z.uuidv4(),
        variable_id: z.uuidv4(),
    });



export const deleteDatasetRequestSchema
    = z.object({
        dataset_id: z.uuidv4(),
    });

export type DeleteDatasetRequest = z.infer<typeof deleteDatasetRequestSchema>;