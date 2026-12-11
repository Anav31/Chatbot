import {
    ResponsiveContainer,
    BarChart,
    Bar,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    PieChart,
    Pie,
    Cell
} from "recharts";


// ==========================================
// Chart Configuration
// ==========================================

const CHART_COLORS = [
    "#2563eb",
    "#16a34a",
    "#f59e0b",
    "#dc2626",
    "#7c3aed",
    "#0891b2"
];


function formatNumber(value) {

    return value.toLocaleString("en-IN");

}


// ==========================================
// Analytics Metric
// ==========================================

export function AnalyticsMetric({
    label,
    value,
    percentage = false
}) {

    const formattedValue = percentage
        ? `${value.toFixed(2)}%`
        : formatNumber(value);

    return (

        <div className="min-w-0 rounded-lg border border-gray-200 bg-gray-50 p-4">

            <p className="text-sm font-medium text-gray-600">
                {label}
            </p>

            <p className="mt-2 break-words text-2xl font-bold text-gray-800">
                {formattedValue}
            </p>

        </div>

    );

}


// ==========================================
// Accessible Chart Data
// ==========================================

function ChartDataList({ data }) {

    return (

        <ul className="mt-4 space-y-2 text-sm">

            {data.map((item, index) => (

                <li
                    key={`${item.name}-${index}`}
                    className="flex items-center justify-between gap-4"
                >

                    <span className="min-w-0 break-words text-gray-600">
                        {item.name}
                    </span>

                    <span className="shrink-0 font-semibold text-gray-800">
                        {formatNumber(item.value)}
                    </span>

                </li>

            ))}

        </ul>

    );

}


// ==========================================
// Analytics Bar Chart
// ==========================================

export function AnalyticsBarChart({
    data,
    horizontal = false,
    color = "#2563eb"
}) {

    if (!data.length || data.every((item) => item.value === 0)) {

        return (

            <p className="py-10 text-center text-sm text-gray-500">
                No recorded activity.
            </p>

        );

    }

    const chartHeight = horizontal
        ? Math.max(260, data.length * 42)
        : 280;

    return (

        <div className="min-w-0">

            <div className="max-h-[500px] overflow-auto">

                <div
                    className="w-full"
                    style={{ height: chartHeight, minWidth: horizontal ? 320 : Math.max(320, data.length * 85) }}
                >

                    <ResponsiveContainer width="100%" height="100%">

                        <BarChart
                            data={data}
                            layout={horizontal ? "vertical" : "horizontal"}
                            margin={{
                                top: 10,
                                right: 20,
                                left: 0,
                                bottom: 10
                            }}
                        >

                            <CartesianGrid
                                strokeDasharray="3 3"
                                stroke="#e5e7eb"
                            />

                            {horizontal ? (

                                <>
                                    <XAxis
                                        type="number"
                                        allowDecimals={false}
                                    />

                                    <YAxis
                                        type="category"
                                        dataKey="name"
                                        width={110}
                                        tick={{ fontSize: 11 }}
                                    />
                                </>

                            ) : (

                                <>
                                    <XAxis
                                        dataKey="name"
                                        tick={{ fontSize: 11 }}
                                    />

                                    <YAxis
                                        allowDecimals={false}
                                        width={50}
                                    />
                                </>

                            )}

                            <Tooltip
                                formatter={(value) => [
                                    formatNumber(Number(value)),
                                    "Count"
                                ]}
                            />

                            <Bar
                                dataKey="value"
                                fill={color}
                                radius={horizontal
                                    ? [0, 5, 5, 0]
                                    : [5, 5, 0, 0]
                                }
                                maxBarSize={45}
                                isAnimationActive={false}
                            />

                        </BarChart>

                    </ResponsiveContainer>

                </div>

            </div>

            <ChartDataList data={data} />

        </div>

    );

}


// ==========================================
// Analytics Donut Chart
// ==========================================

export function AnalyticsDonutChart({ data }) {

    const total = data.reduce(
        (sum, item) => sum + item.value,
        0
    );

    if (total === 0) {

        return (

            <p className="py-10 text-center text-sm text-gray-500">
                No recorded activity.
            </p>

        );

    }

    return (

        <div className="min-w-0">

            <div className="h-64 w-full">

                <ResponsiveContainer width="100%" height="100%">

                    <PieChart>

                        <Pie
                            data={data}
                            dataKey="value"
                            nameKey="name"
                            cx="50%"
                            cy="50%"
                            innerRadius="50%"
                            outerRadius="80%"
                            paddingAngle={2}
                            isAnimationActive={false}
                        >

                            {data.map((item, index) => (

                                <Cell
                                    key={`${item.name}-${index}`}
                                    fill={
                                        CHART_COLORS[
                                            index % CHART_COLORS.length
                                        ]
                                    }
                                />

                            ))}

                        </Pie>

                        <Tooltip
                            formatter={(value) =>
                                formatNumber(Number(value))
                            }
                        />

                    </PieChart>

                </ResponsiveContainer>

            </div>

            <div className="space-y-3">

                {data.map((item, index) => (

                    <div
                        key={`${item.name}-${index}`}
                        className="flex items-center justify-between gap-3 text-sm"
                    >

                        <div className="flex min-w-0 items-center gap-2">

                            <span
                                aria-hidden="true"
                                className="h-3 w-3 shrink-0 rounded-full"
                                style={{
                                    backgroundColor:
                                        CHART_COLORS[
                                            index % CHART_COLORS.length
                                        ]
                                }}
                            />

                            <span className="break-words text-gray-600">
                                {item.name}
                            </span>

                        </div>

                        <span className="shrink-0 font-semibold text-gray-800">

                            {formatNumber(item.value)}

                            {" "}

                            ({((item.value / total) * 100).toFixed(1)}%)

                        </span>

                    </div>

                ))}

            </div>

        </div>

    );

}


// ==========================================
// Analytics Percentage Bar
// ==========================================

export function AnalyticsPercentageBar({
    label,
    value,
    color = "#2563eb"
}) {

    return (

        <div className="space-y-2">

            <div className="flex items-center justify-between gap-3">

                <span className="text-sm font-medium text-gray-600">
                    {label}
                </span>

                <span className="text-sm font-semibold text-gray-800">
                    {value.toFixed(2)}%
                </span>

            </div>

            <div
                role="progressbar"
                aria-label={label}
                aria-valuemin={0}
                aria-valuemax={100}
                aria-valuenow={value}
                className="h-3 overflow-hidden rounded-full bg-gray-200"
            >

                <div
                    className="h-full rounded-full"
                    style={{
                        width: `${value}%`,
                        backgroundColor: color
                    }}
                />

            </div>

        </div>

    );

}