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
        target_variable: z.uuidv4(),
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
        target_variable: z.uuidv4(),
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

export type FilterCondition = z.infer<typeof filterConditionSchema>;



export const createFilterRequestSchema
    = z.object({
        name: z.string(),
        excludes: z.boolean().default(true),
        conditions: z.array(filterConditionSchema),
    });

export type CreateFilterRequest = z.infer<typeof createFilterRequestSchema>;

// The dataset ID scopes the endpoint but is not part of the Pydantic request body.
export const createFilterMutationRequestSchema
    = createFilterRequestSchema.extend({
        dataset_id: z.uuidv4(),
    });

export type CreateFilterMutationRequest
    = z.infer<typeof createFilterMutationRequestSchema>;

export const getFiltersRequestSchema
    = z.object({
        dataset_id: z.uuidv4(),
    });

export type GetFiltersRequest = z.infer<typeof getFiltersRequestSchema>;



export const filterMetadataSchema
    = z.object({
        active: z.boolean().default(true),
        observations_in: z.int(),
        observations_out: z.int(),
        created_at: z.iso.datetime({offset: true}).default(
            () => new Date().toISOString(),
        ),
    });

export const createFilterResponseSchema
    = z.object({
        dataset_id: z.uuidv4(),
        filter_id: z.uuidv4(),
        metadata: filterMetadataSchema,
    });

export const getFilterResponseSchema
    = z.object({
        dataset_id: z.uuidv4(),
        filter_id: z.uuidv4(),
        name: z.string(),
        excludes: z.boolean().default(true),
        conditions: z.array(filterConditionSchema),
        metadata: filterMetadataSchema,
    });

export type GetFilterResponse = z.infer<typeof getFilterResponseSchema>;

export const getFiltersResponseSchema
    = z.array(getFilterResponseSchema);



export const updateFilterRequestSchema
    = z.object({
        name: z.string(),
        active: z.boolean().nullable().optional(),
    });

export type UpdateFilterRequest = z.infer<typeof updateFilterRequestSchema>;

export const updateFilterMutationRequestSchema
    = updateFilterRequestSchema.extend({
        dataset_id: z.uuidv4(),
        filter_id: z.uuidv4(),
    });

export type UpdateFilterMutationRequest
    = z.infer<typeof updateFilterMutationRequestSchema>;

export const updateFilterResponseSchema
    = z.object({
        dataset_id: z.uuidv4(),
        filter_id: z.uuidv4(),
    });

export const deleteFilterRequestSchema
    = z.object({
        dataset_id: z.uuidv4(),
        filter_id: z.uuidv4(),
    });

export type DeleteFilterRequest = z.infer<typeof deleteFilterRequestSchema>;