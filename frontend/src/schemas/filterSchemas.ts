import {z} from "zod";



export const filterValueOperatorSchema = z.enum([
    "equals",
    "not_equals",
    "greater_than",
    "greater_than_equal_to",
    "less_than",
    "less_than_equal_to",
]);

export type FilterValueOperator = z.infer<typeof filterValueOperatorSchema>;

const numericValueOperators: FilterValueOperator[] = [
    "greater_than",
    "greater_than_equal_to",
    "less_than",
    "less_than_equal_to",
];

export const valueConditionSchema
    = z.object({
        type: z.literal("value"),
        target_variable: z.uuid(),
        operator: filterValueOperatorSchema,
        target_values: z.array(z.union([z.string(), z.number()])),
    }).superRefine((condition, context) => {
        if (!numericValueOperators.includes(condition.operator)) return;

        if (condition.target_values.length !== 1) {
            context.addIssue({
                code: "custom",
                path: ["target_values"],
                message: `Operator '${condition.operator}' requires exactly one target value.`,
            });
        }

        if (
            condition.target_values.length === 1
            && typeof condition.target_values[0] !== "number"
        ) {
            context.addIssue({
                code: "custom",
                path: ["target_values", 0],
                message: `Operator '${condition.operator}' only supports numeric values.`,
            });
        }
    });

export const rangeConditionSchema
    = z.object({
        type: z.literal("range"),
        target_variable: z.uuid(),
        min: z.number(),
        max: z.number(),
        inclusive: z.boolean().default(true),
    }).superRefine((condition, context) => {
        if (condition.min >= condition.max) {
            context.addIssue({
                code: "custom",
                path: ["max"],
                message: "min must be less than max.",
            });
        }
    });

export const filterConditionSchema
    = z.discriminatedUnion("type", [
        valueConditionSchema,
        rangeConditionSchema,
    ]);




export const filterMetadataSchema
    = z.object({
        active: z.boolean().default(true),
        observations_in: z.int(),
        observations_out: z.int(),
        created_at: z.string(),
    });

export const filterSchema
    = z.object({
        dataset_id: z.uuid(),
        filter_id: z.uuid(),
        name: z.string(),
        excludes: z.boolean().default(true),
        conditions: z.array(filterConditionSchema),
        metadata: filterMetadataSchema,
    });

export type Filter = z.infer<typeof filterSchema>;




export const createFilterRequestSchema
    = z.object({
        dataset_id: z.uuid(),
        name: z.string(),
        excludes: z.boolean().default(true),
        conditions: z.array(filterConditionSchema),
    });

export type CreateFilterMutationRequest
    = z.infer<typeof createFilterRequestSchema>;

export const createFilterResponseSchema
    = z.object({
        dataset_id: z.uuid(),
        filter_id: z.uuid(),
        metadata: filterMetadataSchema,
    });




export const getFiltersRequestSchema
    = z.object({
        dataset_id: z.uuid(),
    });

export type GetFiltersRequest = z.infer<typeof getFiltersRequestSchema>;

export const getFiltersResponseSchema
    = z.array(filterSchema);





export const updateFilterRequestSchema
    = z.object({
        name: z.string(),
        active: z.boolean().nullable().optional(),
    });

export const updateFilterMutationRequestSchema
    = updateFilterRequestSchema.extend({
        dataset_id: z.uuid(),
        filter_id: z.uuid(),
    });

export type UpdateFilterMutationRequest
    = z.infer<typeof updateFilterMutationRequestSchema>;

export const updateFilterResponseSchema
    = z.object({
        dataset_id: z.uuid(),
        filter_id: z.uuid(),
    });





export const deleteFilterRequestSchema
    = z.object({
        dataset_id: z.uuid(),
        filter_id: z.uuid(),
    });

export type DeleteFilterRequest = z.infer<typeof deleteFilterRequestSchema>;