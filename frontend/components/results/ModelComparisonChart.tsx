"use client";

import { useEffect, useState } from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer } from "recharts";
import { getModelMetrics } from "@/lib/api";

export default function ModelComparisonChart() {
  const [data, setData] = useState<any[]>([]);

  useEffect(() => {
    async function load() {
      const metrics = await getModelMetrics();

      const formatted = Object.keys(metrics).map((model) => ({
        model,
        R2: metrics[model].R2,
        RMSE: metrics[model].RMSE,
      }));

      setData(formatted);
    }

    load();
  }, []);

  return (
    <div className="bg-white p-6 rounded-2xl shadow-md">
      <h2 className="text-xl font-semibold mb-4">
        Algorithm Comparison
      </h2>

      <ResponsiveContainer width="100%" height={300}>
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="model" />
          <YAxis />
          <Tooltip />
          <Bar dataKey="R2" fill="#10b981" />
          <Bar dataKey="RMSE" fill="#f59e0b" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}