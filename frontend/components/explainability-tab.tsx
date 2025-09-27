import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { mockViolations } from "@/lib/mock-data"
import Image from "next/image"

export function ExplainabilityTab() {
  return (
    <Card className="bg-card border-border">
      <CardHeader>
        <CardTitle className="text-card-foreground">AI Model Explainability</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid gap-6">
          {mockViolations.slice(0, 3).map((violation) => (
            <div key={violation.id} className="border border-border rounded-lg p-4">
              <div className="flex items-center gap-4 mb-4">
                <h3 className="font-semibold text-card-foreground">
                  {violation.violationType} - {violation.licensePlate}
                </h3>
                <span className="text-sm text-muted-foreground">
                  Confidence: {(violation.confidence * 100).toFixed(1)}%
                </span>
              </div>
              <div className="grid md:grid-cols-2 gap-4">
                <div>
                  <h4 className="text-sm font-medium text-muted-foreground mb-2">Original Frame</h4>
                  <Image
                    src={violation.thumbnail || "/placeholder.svg"}
                    alt="Original violation frame"
                    width={300}
                    height={200}
                    className="rounded-lg object-cover w-full"
                  />
                </div>
                <div>
                  <h4 className="text-sm font-medium text-muted-foreground mb-2">AI Detection Heatmap</h4>
                  <Image
                    src="/ai-heatmap-showing-violation-detection-areas-highl.jpg"
                    alt="AI detection heatmap"
                    width={300}
                    height={200}
                    className="rounded-lg object-cover w-full"
                  />
                </div>
              </div>
              <div className="mt-4 p-3 bg-muted rounded-lg">
                <p className="text-sm text-muted-foreground">
                  <strong>AI Explanation:</strong> The model detected {violation.violationType.toLowerCase()}
                  behavior by analyzing vehicle position, speed vectors, and traffic signal states. Key detection areas
                  are highlighted in the heatmap showing the regions that contributed most to the violation
                  classification.
                </p>
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  )
}
