import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { mockKPIs } from "@/lib/mock-data"
import { Car, AlertTriangle, TrendingUp, DollarSign } from "lucide-react"

export function KPICards() {
  const cards = [
    {
      title: "Total Vehicles Detected",
      value: mockKPIs.totalVehicles.toLocaleString(),
      icon: Car,
      change: "+12.5%",
      changeType: "positive" as const,
    },
    {
      title: "Total Violations",
      value: mockKPIs.totalViolations.toLocaleString(),
      icon: AlertTriangle,
      change: "-3.2%",
      changeType: "negative" as const,
    },
    {
      title: "Most Common Violation",
      value: mockKPIs.mostCommonViolation,
      icon: TrendingUp,
      change: "45% of total",
      changeType: "neutral" as const,
    },
    {
      title: "Total Fines",
      value: `$${mockKPIs.totalFines.toLocaleString()}`,
      icon: DollarSign,
      change: "+8.7%",
      changeType: "positive" as const,
    },
  ]

  return (
    <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-4">
      {cards.map((card) => {
        const Icon = card.icon
        return (
          <Card key={card.title} className="bg-card border-border">
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">{card.title}</CardTitle>
              <Icon className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-card-foreground">{card.value}</div>
              <p
                className={`text-xs ${
                  card.changeType === "positive"
                    ? "text-green-600"
                    : card.changeType === "negative"
                      ? "text-red-600"
                      : "text-muted-foreground"
                }`}
              >
                {card.change}
              </p>
            </CardContent>
          </Card>
        )
      })}
    </div>
  )
}
