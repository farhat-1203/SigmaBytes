export interface Violation {
  id: string
  thumbnail: string
  violationType: string
  licensePlate: string
  vehicleType: string
  timestamp: string
  confidence: number
  fineAmount: number
  location: string
}

export const mockViolations: Violation[] = [
  {
    id: "V001",
    thumbnail: "/car-speeding-on-highway.jpg",
    violationType: "Speeding",
    licensePlate: "ABC-1234",
    vehicleType: "Sedan",
    timestamp: "2024-01-15 14:23:45",
    confidence: 0.94,
    fineAmount: 150,
    location: "Highway 101, Mile 45",
  },
  {
    id: "V002",
    thumbnail: "/truck-running-red-light.jpg",
    violationType: "Red Light",
    licensePlate: "XYZ-5678",
    vehicleType: "Truck",
    timestamp: "2024-01-15 14:18:22",
    confidence: 0.98,
    fineAmount: 200,
    location: "Main St & 5th Ave",
  },
  {
    id: "V003",
    thumbnail: "/motorcycle-illegal-lane-change.jpg",
    violationType: "Illegal Lane Change",
    licensePlate: "MOT-9876",
    vehicleType: "Motorcycle",
    timestamp: "2024-01-15 14:15:10",
    confidence: 0.87,
    fineAmount: 100,
    location: "Interstate 95, Exit 12",
  },
  {
    id: "V004",
    thumbnail: "/suv-parking-violation.jpg",
    violationType: "Parking Violation",
    licensePlate: "SUV-4321",
    vehicleType: "SUV",
    timestamp: "2024-01-15 14:12:33",
    confidence: 0.91,
    fineAmount: 75,
    location: "Downtown Parking Zone A",
  },
  {
    id: "V005",
    thumbnail: "/van-stop-sign-violation.jpg",
    violationType: "Stop Sign",
    licensePlate: "VAN-8765",
    vehicleType: "Van",
    timestamp: "2024-01-15 14:08:17",
    confidence: 0.89,
    fineAmount: 125,
    location: "Oak St & Pine Ave",
  },
]

export const mockAnalytics = {
  violationsOverTime: [
    { time: "00:00", violations: 12 },
    { time: "04:00", violations: 8 },
    { time: "08:00", violations: 45 },
    { time: "12:00", violations: 67 },
    { time: "16:00", violations: 89 },
    { time: "20:00", violations: 34 },
  ],
  violationsByType: [
    { type: "Speeding", count: 145, percentage: 45 },
    { type: "Red Light", count: 89, percentage: 28 },
    { type: "Parking", count: 56, percentage: 17 },
    { type: "Lane Change", count: 32, percentage: 10 },
  ],
}

export const mockKPIs = {
  totalVehicles: 2847,
  totalViolations: 322,
  mostCommonViolation: "Speeding",
  totalFines: 48750,
}
