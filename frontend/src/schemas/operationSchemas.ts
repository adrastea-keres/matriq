import { z } from "zod";

export const operationOperandSchema
    = z.object({
        label: z.string(),
        role: z.string(),
        type: z.string(),
        constraints: z.array(z.string()).nullable(),

        operand_min: z.number().nullable(),
        operand_max: z.number().nullable(),

        value_min: z.number().nullable(),
        value_max: z.number().nullable(),
        value_exclusive: z.boolean().nullable(),
        value_default: z.number().nullable(),
    });

export type OperationDefinitionOperand
    = z.infer<typeof operationOperandSchema>;

export const operationDefinitionSchema
    = z.object({
        operation_id: z.string(),
        name: z.string(),
        description: z.string(),
        domain: z.string(),
        category: z.string(),
        operands: z.array(operationOperandSchema),
    });



export const getOperationDefinitionsResponseSchema
    = z.array(operationDefinitionSchema);







// Operation result creation HTTP request
export const operationRequestOperandSchema
    = z.discriminatedUnion("type", [
        z.object({
            type: z.literal("variable"),
            value: z.uuidv4(),
            dataset_id: z.uuidv4(),
        }),
        z.object({
            type: z.literal("vector"),
            value: z.uuidv4(),
        }),
        z.object({
            type: z.literal("matrix"),
            value: z.uuidv4(),
        }),
        z.object({
            type: z.literal("scalar"),
            value: z.number(),
        }),
    ]);

export type OperationRequestOperand
    = z.infer<typeof operationRequestOperandSchema>;

export const operationRequestSchema
    = z.object({
        name: z.string(),
        description: z.string(),
        domain: z.string(),
        category: z.string(),
        operation_id: z.string(),
        operands: z.array(operationRequestOperandSchema),
    });

export type OperationRequest
    = z.infer<typeof operationRequestSchema>;






// Operation result item used for operation results

const recommendedVisualSchema
    = z.enum([
        "bar",
        "histogram",
        "box_plot",
        "line",
        "scatter",
        "heatmap",
        "table",
        "number",
        "text",
    ]);

const operationResultTableSchema
    = z.object({
        columns: z.array(z.string()),
        rows: z.array(z.array(z.union([z.number(), z.string(), z.null()]))),
    }).superRefine((
        table,
        context
    ) => {
        table.rows.forEach((row, index) => {
            if (row.length !== table.columns.length) {
                context.addIssue({
                    code: "custom",
                    message: `Row ${index} has ${row.length} cells, but expected ${table.columns.length}.`,
                    path: ["rows", index],
                });
            }
        });
    });

const operationResultItemBaseSchema
    = z.object({
        id: z.uuidv4(),
        label: z.string(),
        interpretation: z.string(),
        recommended_visual: recommendedVisualSchema.nullable(),
    });

export const operationResultItemSchema
    = z.discriminatedUnion("type", [
        operationResultItemBaseSchema.extend({
            type: z.literal("scalar"),
            value: z.number(),
        }),
        operationResultItemBaseSchema.extend({
            type: z.literal("vector"),
            value: z.array(z.number()),
        }),
        operationResultItemBaseSchema.extend({
            type: z.literal("matrix"),
            value: z.array(z.array(z.number())),
        }),
        operationResultItemBaseSchema.extend({
            type: z.literal("text"),
            value: z.string(),
        }),
        operationResultItemBaseSchema.extend({
            type: z.literal("categorical_vector"),
            value: z.array(z.string()),
        }),
        operationResultItemBaseSchema.extend({
            type: z.literal("table"),
            value: operationResultTableSchema,
        }),
    ]);

export type OperationResultItem
    = z.infer<typeof operationResultItemSchema>;




// Operation result creation HTTP responses

const operationResultFieldsSchema
    = z.object({
        name: z.string(),
        description: z.string(),

        domain: z.string(),
        category: z.string(),
        operation_id: z.string(),
        operation_name: z.string(),
        operand_names: z.array(z.union([z.string(), z.number()])),
        filters_applied: z.array(z.string()),

        result_items: z.array(operationResultItemSchema),
        metadata: z.object({
            created_at: z.iso.datetime({offset: true}),
        }),
    });

export const operationResultSchema
    = operationResultFieldsSchema.extend({
        operation_result_id: z.uuidv4(),
    });

export type OperationResult = z.infer<typeof operationResultSchema>;

export const operationResponseSchema
    = z.object({
        operation_result: operationResultFieldsSchema.extend({
            id: z.uuidv4(),
        }),
    });






export const getOperationResultsResponseSchema
    = z.array(operationResultSchema);





export const deleteOperationResultRequestSchema
    = z.object({
        operation_result_id: z.uuidv4(),
    });

export type DeleteOperationResultRequest
    = z.infer<typeof deleteOperationResultRequestSchema>;