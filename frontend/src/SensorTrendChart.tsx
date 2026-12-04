
import { useEffect, useState } from 'react'
import {
  CartesianGrid,
  Line,
  ReferenceLine,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
const API_BASE_URL = import.meta.env.VITE_API_URL ?? ''
type SensorReading = {
  component_id: string
  sensor_type: string
  measured_value: number
  unit: string
  recorded_at: string
  isAnomaly?: boolean
  anomalyScore?: number
}

type AnomalyEvent = {
  component_id: string
  sensor_type: string
  measured_value: number
  detected_at: string
  anomaly_score: number
}

type SensorTrendChartProps = {
  componentId: string
  sensorType: string
  title: string
}

function SensorTrendChart({
  componentId,
  sensorType,
  title,
}: SensorTrendChartProps) {
  const [data, setData] = useState<SensorReading[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const controller = new AbortController()

    const fetchSensorHistory = async () => {
      try {
        const params = new URLSearchParams({
          component_id: componentId,
          sensor_type: sensorType,
          limit: '60',
        })

        const response = await fetch(
          `${API_BASE_URL}/api/v1/sensor-history?${params.toString()}`,
          { signal: controller.signal },
        )

        if (!response.ok) {
          throw new Error('Sensor verileri alınamadı.')
        }

        const readings: SensorReading[] = await response.json()

        let anomalyEvents: AnomalyEvent[] = []

        try {
          const anomalyResponse = await fetch(
            `${API_BASE_URL}/api/v1/anomalies/history?limit=50`,
            { signal: controller.signal },
          )

          if (anomalyResponse.ok) {
            anomalyEvents = await anomalyResponse.json()
          }
        } catch (anomalyError) {
          if (
            anomalyError instanceof Error &&
            anomalyError.name === 'AbortError'
          ) {
            return
          }
        }

        
const anomalyMap = new Map(
  anomalyEvents
    .filter(
      event =>
        event.component_id === componentId &&
        event.sensor_type === sensorType,
    )
    .map(event => [
      new Date(event.detected_at).getTime(),
      event,
    ]),
)

const updatedReadings = readings.map(reading => {
  const anomaly = anomalyMap.get(
    new Date(reading.recorded_at).getTime(),
  )

  return {
    ...reading,
    isAnomaly: Boolean(anomaly),
    anomalyScore: anomaly?.anomaly_score,
  }
})

setData(updatedReadings)
setError('')


        setData(updatedReadings)
        setError('')
      } catch (err) {
        if (err instanceof Error && err.name !== 'AbortError') {
          setError(err.message)
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      }
    }

    fetchSensorHistory()

    const interval = window.setInterval(fetchSensorHistory, 5000)

    return () => {
      window.clearInterval(interval)
      controller.abort()
    }
  }, [componentId, sensorType])

  const formatTime = (value: string) => {
    return new Date(value).toLocaleTimeString('tr-TR', {
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
    })
  }

  return (
    <div className="sensor-chart-card">
      <div className="sensor-chart-header">
        <h3>{title}</h3>
        <span className="sensor-live-indicator">LIVE</span>
      </div>

      {loading ? (
        <p>Veriler yükleniyor...</p>
      ) : error ? (
        <p>{error}</p>
      ) : data.length === 0 ? (
        <p>Henüz sensör verisi bulunmuyor.</p>
      ) : (
        <div className="sensor-chart-container">
          <ResponsiveContainer width="100%" height={240}>
            <LineChart data={data}>
              <CartesianGrid strokeDasharray="3 3" stroke="#303943" />

              <XAxis
                dataKey="recorded_at"
                tickFormatter={formatTime}
                minTickGap={35}
                stroke="#89939e"
                tick={{ fontSize: 11 }}
              />

              <YAxis
                stroke="#89939e"
                tick={{ fontSize: 11 }}
                domain={['auto', 'auto']}
              />

             <Tooltip
  labelFormatter={label =>
    `Detected time: ${formatTime(String(label))}`
  }
  formatter={(value, _name, item) => {
    const reading = item.payload

    if (reading.isAnomaly) {
      return [
        `${value} ${reading.unit} | Anomaly Score: ${reading.anomalyScore?.toFixed(4)}`,
        'AI ANOMALY',
      ]
    }

    return [
      `${value} ${reading.unit}`,
      title,
    ]
  }}
  contentStyle={{
    backgroundColor: '#151c24',
    border: '1px solid #394552',
    borderRadius: '6px',
    color: '#ffffff',
  }}
/>

              <Line
                type="monotone"
                dataKey="measured_value"
                stroke="#36a3d9"
                strokeWidth={2}
                dot={props => {
                  const { cx, cy, payload } = props

                  if (!payload?.isAnomaly) return null

                  return (
                    <circle
                      cx={cx}
                      cy={cy}
                      r={5}
                      fill="#ef4444"
                      stroke="#ffffff"
                      strokeWidth={1.5}
                    />
                  )
                }}
                activeDot={{ r: 5 }}
                isAnimationActive={false}
              />

              {/* PSU voltage */}
              {componentId === 'PSU-001' && sensorType === 'voltage' && (
                <ReferenceLine
                  y={20}
                  stroke="#ef4444"
                  strokeDasharray="6 4"
                  label={{
                    value: 'CRITICAL: 20V',
                    fill: '#ef4444',
                    fontSize: 10,
                    position: 'insideTopRight',
                  }}
                />
              )}

              {/* COOL temperature */}
              {componentId === 'COOL-001' && sensorType === 'temperature' && (
                <ReferenceLine
                  y={50}
                  stroke="#ef4444"
                  strokeDasharray="6 4"
                  label={{
                    value: 'CRITICAL: 50°C',
                    fill: '#ef4444',
                    fontSize: 10,
                    position: 'insideTopRight',
                  }}
                />
              )}

              {/* PROC utilization */}
              {componentId === 'PROC-001' && sensorType === 'utilization' && (
                <ReferenceLine
                  y={95}
                  stroke="#ef4444"
                  strokeDasharray="6 4"
                  label={{
                    value: 'CRITICAL: 95%',
                    fill: '#ef4444',
                    fontSize: 10,
                    position: 'insideTopRight',
                  }}
                />
              )}

              {/* MON signal quality */}
              {componentId === 'MON-001' && sensorType === 'signal_quality' && (
                <ReferenceLine
                  y={60}
                  stroke="#ef4444"
                  strokeDasharray="6 4"
                  label={{
                    value: 'CRITICAL: 60',
                    fill: '#ef4444',
                    fontSize: 10,
                    position: 'insideTopRight',
                  }}
                />
              )}
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  )
}

export default SensorTrendChart
