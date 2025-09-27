import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Progress } from "@/components/ui/progress"
import { Download, FileText } from "lucide-react"

export function AuditReportTab() {
  const metrics = [
    { name: "Model Accuracy", value: 94.2, target: 95, status: "good" },
    { name: "Fairness Score", value: 87.8, target: 85, status: "excellent" },
    { name: "Drift Detection", value: 12.3, target: 15, status: "good" },
    { name: "Bias Mitigation", value: 91.5, target: 90, status: "excellent" },
  ]

  const getStatusColor = (status: string) => {
    switch (status) {
      case "excellent":
        return "text-green-600"
      case "good":
        return "text-blue-600"
      case "warning":
        return "text-yellow-600"
      default:
        return "text-red-600"
    }
  }

  return (
    <Card className="bg-card border-border">
      <CardHeader>
        <CardTitle className="text-card-foreground">Model Audit Report</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-6">
          <div className="grid gap-4">
            {metrics.map((metric) => (
              <div key={metric.name} className="space-y-2">
                <div className="flex justify-between items-center">
                  <span className="text-sm font-medium text-card-foreground">{metric.name}</span>
                  <span className={`text-sm font-semibold ${getStatusColor(metric.status)}`}>{metric.value}%</span>
                </div>
                <Progress value={metric.value} className="h-2" />
                <div className="flex justify-between text-xs text-muted-foreground">
                  <span>Target: {metric.target}%</span>
                  <span className={getStatusColor(metric.status)}>
                    {metric.status.charAt(0).toUpperCase() + metric.status.slice(1)}
                  </span>
                </div>
              </div>
            ))}
          </div>

          <div className="border-t border-border pt-6">
            <h3 className="text-lg font-semibold text-card-foreground mb-4">Generate Reports</h3>
            <div className="grid gap-3 md:grid-cols-2">
              <Button className="justify-start gap-2 bg-transparent" variant="outline">
                <FileText className="h-4 w-4" />
                Generate Compliance Report
              </Button>
              <Button className="justify-start gap-2 bg-transparent" variant="outline">
                <Download className="h-4 w-4" />
                Export Performance Metrics
              </Button>
              <Button className="justify-start gap-2 bg-transparent" variant="outline">
                <FileText className="h-4 w-4" />
                Bias Analysis Report
              </Button>
              <Button className="justify-start gap-2 bg-transparent" variant="outline">
                <Download className="h-4 w-4" />
                Model Drift Analysis
              </Button>
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}
