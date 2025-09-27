"use client"

import { useState } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog"
import { mockViolations, type Violation } from "@/lib/mock-data"
import { Eye, Download } from "lucide-react"
import Image from "next/image"

export function ViolationsTable() {
  const [selectedViolation, setSelectedViolation] = useState<Violation | null>(null)

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.9) return "bg-green-100 text-green-800"
    if (confidence >= 0.8) return "bg-yellow-100 text-yellow-800"
    return "bg-red-100 text-red-800"
  }

  return (
    <Card className="bg-card border-border">
      <CardHeader>
        <CardTitle className="text-card-foreground">Recent Violations</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-border">
                <th className="text-left py-3 px-2 text-sm font-medium text-muted-foreground">Snapshot</th>
                <th className="text-left py-3 px-2 text-sm font-medium text-muted-foreground">Violation</th>
                <th className="text-left py-3 px-2 text-sm font-medium text-muted-foreground">License Plate</th>
                <th className="text-left py-3 px-2 text-sm font-medium text-muted-foreground">Vehicle</th>
                <th className="text-left py-3 px-2 text-sm font-medium text-muted-foreground">Time</th>
                <th className="text-left py-3 px-2 text-sm font-medium text-muted-foreground">Confidence</th>
                <th className="text-left py-3 px-2 text-sm font-medium text-muted-foreground">Fine</th>
                <th className="text-left py-3 px-2 text-sm font-medium text-muted-foreground">Actions</th>
              </tr>
            </thead>
            <tbody>
              {mockViolations.map((violation) => (
                <tr key={violation.id} className="border-b border-border hover:bg-muted/50">
                  <td className="py-3 px-2">
                    <Image
                      src={violation.thumbnail || "/placeholder.svg"}
                      alt="Violation snapshot"
                      width={60}
                      height={40}
                      className="rounded object-cover"
                    />
                  </td>
                  <td className="py-3 px-2">
                    <Badge variant="outline" className="text-xs">
                      {violation.violationType}
                    </Badge>
                  </td>
                  <td className="py-3 px-2 font-mono text-sm text-card-foreground">{violation.licensePlate}</td>
                  <td className="py-3 px-2 text-sm text-card-foreground">{violation.vehicleType}</td>
                  <td className="py-3 px-2 text-sm text-muted-foreground">
                    {new Date(violation.timestamp).toLocaleString()}
                  </td>
                  <td className="py-3 px-2">
                    <Badge className={getConfidenceColor(violation.confidence)}>
                      {(violation.confidence * 100).toFixed(0)}%
                    </Badge>
                  </td>
                  <td className="py-3 px-2 text-sm font-semibold text-card-foreground">${violation.fineAmount}</td>
                  <td className="py-3 px-2">
                    <div className="flex gap-2">
                      <Dialog>
                        <DialogTrigger asChild>
                          <Button variant="outline" size="sm" onClick={() => setSelectedViolation(violation)}>
                            <Eye className="h-3 w-3" />
                          </Button>
                        </DialogTrigger>
                        <DialogContent className="max-w-2xl">
                          <DialogHeader>
                            <DialogTitle>Violation Details - {violation.id}</DialogTitle>
                          </DialogHeader>
                          <div className="grid gap-4">
                            <div className="grid grid-cols-2 gap-4">
                              <div>
                                <Image
                                  src={violation.thumbnail || "/placeholder.svg"}
                                  alt="Violation snapshot"
                                  width={300}
                                  height={200}
                                  className="rounded-lg object-cover w-full"
                                />
                              </div>
                              <div>
                                <Image
                                  src="/ai-heatmap-overlay-showing-violation-detection.jpg"
                                  alt="AI Detection Heatmap"
                                  width={300}
                                  height={200}
                                  className="rounded-lg object-cover w-full"
                                />
                              </div>
                            </div>
                            <div className="grid grid-cols-2 gap-4 text-sm">
                              <div>
                                <strong>License Plate:</strong> {violation.licensePlate}
                              </div>
                              <div>
                                <strong>Vehicle Type:</strong> {violation.vehicleType}
                              </div>
                              <div>
                                <strong>Violation:</strong> {violation.violationType}
                              </div>
                              <div>
                                <strong>Confidence:</strong> {(violation.confidence * 100).toFixed(1)}%
                              </div>
                              <div>
                                <strong>Fine Amount:</strong> ${violation.fineAmount}
                              </div>
                              <div>
                                <strong>Location:</strong> {violation.location}
                              </div>
                            </div>
                          </div>
                        </DialogContent>
                      </Dialog>
                      <Button variant="outline" size="sm">
                        <Download className="h-3 w-3" />
                      </Button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </CardContent>
    </Card>
  )
}
