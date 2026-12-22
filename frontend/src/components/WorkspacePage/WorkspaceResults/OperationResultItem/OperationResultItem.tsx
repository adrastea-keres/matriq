import "./OperationResultItem.css";
import type {OperationResultItem} from "../../../../schemas/operationSchemas.ts";
import Banner from "../../../utils/Banner/Banner.tsx";
import {faCircleInfo} from "@fortawesome/free-solid-svg-icons";
import MathDisplay from "../../../utils/MathDisplay/MathDisplay.tsx";
import {arrayToLatex} from "../../../../utils.ts";

type ResultTableCell = string | number | null;

interface IResultValueTable {
    columns: string[];
    rows: ResultTableCell[][];
}

function ResultValueTable({columns, rows}: IResultValueTable) {
    return <div className="operation-result-table-wrapper">
        <table className="operation-result-table">
            <thead>
                <tr>
                    {columns.map((column, index) => (
                        <th key={index} scope="col">{column}</th>
                    ))}
                </tr>
            </thead>
            <tbody>
                {rows.map((row, rowIndex) => (
                    <tr key={rowIndex}>
                        {row.map((cell, columnIndex) => (
                            <td key={columnIndex}>{cell ?? ""}</td>
                        ))}
                    </tr>
                ))}
            </tbody>
        </table>
    </div>;
}

interface IResultItem {
    resultItem: OperationResultItem;
}

export default function OperationResultItem({resultItem}: IResultItem) {
    const isTabular = resultItem.type === "table"
        || resultItem.type === "categorical_vector";

    const value = (() => {
        switch (resultItem.type) {
        case "scalar":
            return resultItem.value.toFixed(2);
        case "vector":
            return <MathDisplay latex={arrayToLatex(
                resultItem.value.map(value => Number(value.toFixed(2)))
            )} />;
        case "matrix":
            return <MathDisplay latex={arrayToLatex(
                resultItem.value.map(row =>
                    row.map(value => Number(value.toFixed(2)))
                )
            )} />;
        case "text":
            return resultItem.value;
        case "categorical_vector":
            return <ResultValueTable
                columns={["#", "Category"]}
                rows={resultItem.value.map((category, index) => [index + 1, category])}
            />;
        case "table":
            return <ResultValueTable
                columns={resultItem.value.columns}
                rows={resultItem.value.rows}
            />;
        }
    })();

    return <div className="operation-result-item">
        <span className="operation-result-item-label">
            {resultItem.label}
        </span>

        {/*Tabular = table display, prominent = bold and kinda big*/}
        <span className={`operation-result-item-value ${isTabular ? "tabular" : "prominent"}`}>
            {value}
        </span>

        <Banner
            text={resultItem.interpretation}
            icon={faCircleInfo}
            variant="interpretation"
            size="small"
            className="operation-result-item-interpretation"
        />
    </div>;
}