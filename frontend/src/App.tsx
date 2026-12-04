import SensorTrendChart from './SensorTrendChart'
import { Suspense, useEffect, useState } from 'react'
import { Canvas } from '@react-three/fiber'
import {
  OrbitControls,
  Environment,
  useGLTF,
  useAnimations
} from '@react-three/drei'
import './App.css'
import * as THREE from 'three'
import type { ThreeEvent } from '@react-three/fiber'
const API_BASE_URL = import.meta.env.VITE_API_URL ?? ''
function Loading() {
  return null
}

function DeviceModel({
  isOpen,
  onSelect,
  healthScores
}: {
  isOpen: boolean
  onSelect: (name: string) => void
  healthScores: HealthScore[]
}) {
  const { scene, animations } = useGLTF('/models/ESTU_001_v03.glb')

  useEffect(() => {
    const frontPanel = scene.getObjectByName('ESTU001_Front_Panel')

    if (frontPanel) {
      frontPanel.visible = !isOpen
    }
  }, [scene, isOpen])

  
  
  useEffect(() => {
    const statusByComponent = new Map(
      healthScores.map(item => [
        item.component_id,
        item.health_status
      ])
    )

    // MON-001: Üç ayrı LED nesnesi
    const monitorStatus = statusByComponent.get('MON-001')

    if (monitorStatus) {
      const green = scene.getObjectByName('MON_Status_Green')
      const amber = scene.getObjectByName('MON_Status_Amber')
      const red = scene.getObjectByName('MON_Status_Red')

      if (green) green.visible = monitorStatus === 'Healthy'
      if (amber) amber.visible = monitorStatus === 'Warning'
      if (red) red.visible = monitorStatus === 'Critical'
    }

    // Diğer modüller: Tek LED nesnesinin rengini değiştir
    const ledConfigurations = [
  { componentId: 'PSU-001', objectName: 'PSU_Status_LED' },
  { componentId: 'COOL-001', objectName: 'COOL_Status_LED' },
  { componentId: 'PROC-001', objectName: 'PROC_Status_LED' }
]

    ledConfigurations.forEach(({ componentId, objectName }) => {
      const status = statusByComponent.get(componentId)
      if (!status) return

      const led = scene.getObjectByName(objectName) as THREE.Mesh | null
      console.log(
  componentId,
  objectName,
  status,
  Boolean(led)
)

      if (!led || !('material' in led)) return

      // Ortak malzemeyi bir kez kopyala
      if (!led.userData.healthLedMaterial) {
        const original = led.material

        led.userData.healthLedMaterial = Array.isArray(original)
          ? original.map(material => material.clone())
          : original.clone()

        led.material = led.userData.healthLedMaterial
      }

      const materials = Array.isArray(led.material)
        ? led.material
        : [led.material]

      const color =
        status === 'Healthy' ? '#22c55e' :
        status === 'Warning' ? '#eab308' :
        '#ef4444'

      materials.forEach(material => {
        const ledMaterial = material as THREE.MeshStandardMaterial

        ledMaterial.color.set(color)
        ledMaterial.emissive.set(color)
        ledMaterial.emissiveIntensity = 1.2
        ledMaterial.needsUpdate = true
      })
    })

  }, [scene, healthScores])


  const { actions } = useAnimations(animations, scene)

  useEffect(() => {
    const action = actions['ESTU001_Service_Door_Hinge_PivotAction']

    if (!action) return

    action.paused = false
    action.reset()
    action.setLoop(THREE.LoopOnce, 1)
    action.clampWhenFinished = true
    action.timeScale = isOpen ? 1 : -1
    action.play()

    return () => {
      action.stop()
    }
  }, [actions, isOpen])

  return (
    <primitive
  object={scene}
  scale={1}
  position={[0, -1, 0]}
  onClick={(event: ThreeEvent<MouseEvent>) => onSelect(event.object.name)}
/>
  )
}

type HealthScore = {
  component_id: string
  health_score: number
  health_status: string
  average_anomaly_frequency: number
  average_severity_risk: number
  average_trend_risk: number
}

type AnomalyEvent = {
  anomaly_id: number
  component_id: string
  sensor_type: string
  measured_value: number
  anomaly_score: number
  detected_at: string
  model_name: string
  status: 'New' | 'Acknowledged' | 'Resolved'
  acknowledged_at: string | null
  resolved_at: string | null
  updated_at: string | null
}


function getAnomalyClassification(event: AnomalyEvent): {
  description: string
  severity: 'Critical' | 'Warning' | 'Review'
} {
  const { component_id, sensor_type, measured_value } = event

  if (component_id === 'PSU-001' && sensor_type === 'voltage' && measured_value < 20) {
    return { description: 'Low Voltage', severity: 'Critical' }
  }

  if (component_id === 'COOL-001' && sensor_type === 'temperature' && measured_value > 50) {
    return { description: 'High Temperature', severity: 'Critical' }
  }

  if (component_id === 'PROC-001' && sensor_type === 'utilization' && measured_value > 95) {
    return { description: 'High Processing Load', severity: 'Critical' }
  }

  if (component_id === 'PROC-001' && sensor_type === 'utilization' && measured_value > 90) {
    return { description: 'High Processing Load', severity: 'Warning' }
  }

  if (component_id === 'MON-001' && sensor_type === 'signal_quality' && measured_value < 60) {
    return { description: 'Low Signal Quality', severity: 'Critical' }
  }

  if (component_id === 'MON-001' && sensor_type === 'signal_quality' && measured_value < 70) {
    return { description: 'Low Signal Quality', severity: 'Warning' }
  }

  return {
    description: 'Unusual Sensor Pattern',
    severity: 'Review'
  }
}


function App() {
  const [isOpen, setIsOpen] = useState(false)
  const [selectedComponent, setSelectedComponent] = useState<string | null>(null)

  const [healthScores, setHealthScores] = useState<HealthScore[]>([])
  const [apiError, setApiError] = useState<string | null>(null)
  const [anomalyEvents, setAnomalyEvents] = useState<AnomalyEvent[]>([])
  const [severityFilter, setSeverityFilter] = useState('All')
  const [componentFilter, setComponentFilter] = useState('All')
  const updateAlarmStatus = async (
  anomalyId: number,
  status: 'Acknowledged' | 'Resolved'
) => {
  try {
    const response = await fetch(
      `${API_BASE_URL}/api/v1/alarms/${anomalyId}?status=${status}`,
      { method: 'PATCH' }
    )

    if (!response.ok) {
      throw new Error('Alarm status update failed')
    }

    const updatedAlarm = await response.json()

    setAnomalyEvents(previous =>
      previous.map(event =>
        event.anomaly_id === anomalyId
          ? { ...event, ...updatedAlarm }
          : event
      )
    )
  } catch (error) {
    console.error('Alarm update error:', error)
    alert('Alarm durumu güncellenemedi.')
  }
}

   useEffect(() => {
    const fetchHealthScores = () => {
      fetch(`${API_BASE_URL}/api/v1/health-scores`)
        .then(response => {
          if (!response.ok) {
            throw new Error('API bağlantı hatası')
          }
          return response.json()
        })
        .then(data => {
          setHealthScores(data)
          setApiError(null)
        })
        .catch(error => {
          setApiError(error.message)
        })
    }

    fetchHealthScores()

    const interval = setInterval(fetchHealthScores, 5000)

    return () => clearInterval(interval)
  }, [])
    useEffect(() => {
    const fetchAnomalyHistory = () => {
      fetch(`${API_BASE_URL}/api/v1/alarms`)
        .then(response => {
          if (!response.ok) {
            throw new Error('Anomaly history API error')
          }
          return response.json()
        })
        .then(data => {
  console.log('ALARM DATA:', data)
  setAnomalyEvents(data)
})
        .catch(error => console.error(error))
    }

    fetchAnomalyHistory()

    const interval = setInterval(fetchAnomalyHistory, 5000)

    return () => clearInterval(interval)
  }, [])
const filteredAnomalyEvents = anomalyEvents.filter(event => {
  const matchesSeverity =
    severityFilter === 'All' ||
    getAnomalyClassification(event).severity === severityFilter

  const matchesComponent =
    componentFilter === 'All' ||
    event.component_id === componentFilter

  return matchesSeverity && matchesComponent
})

const criticalCount = anomalyEvents.filter(
  event => getAnomalyClassification(event).severity === 'Critical'
).length

const warningCount = anomalyEvents.filter(
  event => getAnomalyClassification(event).severity === 'Warning'
).length

const reviewCount = anomalyEvents.filter(
  event => getAnomalyClassification(event).severity === 'Review'
).length

const totalAlarmCount = criticalCount + warningCount + reviewCount
const latestCriticalAlert = anomalyEvents
  .filter(
    event =>
      getAnomalyClassification(event).severity === 'Critical'
  )
  .sort(
    (a, b) =>
      new Date(b.detected_at).getTime() -
      new Date(a.detected_at).getTime()
  )[0]

function getComponentInfo(component: string): {
  title: string
  type: string
  description: string
} {
  if (component.includes("PSU")) {
    return {
      title: "PSU-001",
      type: "Power Supply Unit",
      description: "Power distribution and voltage regulation module.",
    }
  }

  if (component.includes("COOL")) {
    return {
      title: "COOL-001",
      type: "Cooling Unit",
      description: "Thermal management and active cooling module.",
    }
  }

  if (component.includes("PROC")) {
    return {
      title: "PROC-001",
      type: "Processing Unit",
      description: "Main processing and data management module.",
    }
  }

  if (component.includes("MON")) {
    return {
      title: "MON-001",
      type: "Sensor Monitoring Unit",
      description: "Sensor data acquisition and status monitoring module.",
    }
  }

  return {
    title: component,
    type: "Equipment Component",
    description: "Selected component of ESTU-001.",
  }
}

  return (
    <main className="dashboard">
      <header className="topbar">
        <div className="brand">
          <span className="brand-mark">S</span>
          <div>
            <h1>SENTINEL TWIN</h1>
            <p>AI-POWERED DIGITAL TWIN PLATFORM</p>
          </div>
        </div>
        <div className="system-status">
          <span className="status-dot" />
          SYSTEM ONLINE
        </div>
      </header>

      <section className="content">
        <div className="page-heading">
          <div>
            <p className="eyebrow">DIGITAL TWIN / ASSET OVERVIEW</p>
            <h2>Equipment Monitoring</h2>
          </div>
          <span className="asset-tag">ESTU-001</span>
        </div>

        <div className="model-card">
          <div className="model-heading">
            <div>
              <h3>3D ASSET VISUALIZATION</h3>
              <p>Interactive equipment model</p>
            </div>
            <span className="live-tag">LIVE VIEW</span>
          </div>

          <div className="model-view">
            <Canvas camera={{ position: [4, 3, 6], fov: 45 }}>
              <ambientLight intensity={1.5} />
              <directionalLight position={[5, 5, 5]} intensity={2} />
              <Suspense fallback={<Loading />}>
                <DeviceModel
  isOpen={isOpen}
  onSelect={setSelectedComponent}
  healthScores={healthScores}
/>
                <Environment preset="city" />
              </Suspense>
              <OrbitControls
                makeDefault
                enableDamping
                minDistance={2}
                maxDistance={12}
              />
            </Canvas>
            <div className="door-controls">
  <button
    className={!isOpen ? 'active' : ''}
    onClick={() => setIsOpen(false)}
  >
    CLOSE SERVICE PANEL
  </button>

  <button
    className={isOpen ? 'active' : ''}
    onClick={() => setIsOpen(true)}
  >
    OPEN SERVICE PANEL
  </button>
</div>
            <div className="model-hint">DRAG TO ROTATE · SCROLL TO ZOOM</div>
          </div>
        </div>
{selectedComponent && (
  <div className="info-card">
    <p className="eyebrow">COMPONENT INSPECTION</p>
    <h2>{getComponentInfo(selectedComponent).title}</h2>
    <h3>{getComponentInfo(selectedComponent).type}</h3>
    <p>{getComponentInfo(selectedComponent).description}</p>
    <p>Object: {selectedComponent}</p>

    <button onClick={() => setSelectedComponent(null)}>
      CLEAR SELECTION
    </button>
  </div>
)} <div className="health-monitoring">
  <div className="health-heading">
    <p className="eyebrow">AI-POWERED MONITORING</p>
    <h2>COMPONENT HEALTH STATUS</h2>
  </div>

  {apiError && (
    <p className="api-error">API ERROR: {apiError}</p>
  )}

  {healthScores.length === 0 && !apiError && (
    <p>Loading health data...</p>
  )}

  <div className="health-grid">
    {healthScores.map((item) => (
      <div
        className={`health-card ${item.health_status.toLowerCase()}`}
        key={item.component_id}
      >
        <p>{item.component_id}</p>
        <h3>{item.health_score.toFixed(1)}%</h3>
        <span>{item.health_status}</span>
      </div>
    ))}
  </div>
</div>


<div className="sensor-trends">
  <div className="health-heading">
    <p className="eyebrow">SENSOR DATA ANALYTICS</p>
    <h2>SENSOR TREND MONITORING</h2>
  </div>


<div className="sensor-chart-grid">

  {/* POWER SUPPLY UNIT */}
  <SensorTrendChart
    componentId="PSU-001"
    sensorType="voltage"
    title="PSU-001 / Voltage"
  />

  <SensorTrendChart
    componentId="PSU-001"
    sensorType="current"
    title="PSU-001 / Current"
  />

  <SensorTrendChart
    componentId="PSU-001"
    sensorType="temperature"
    title="PSU-001 / Temperature"
  />

  {/* COOLING UNIT */}
  <SensorTrendChart
    componentId="COOL-001"
    sensorType="temperature"
    title="COOL-001 / Temperature"
  />

  <SensorTrendChart
    componentId="COOL-001"
    sensorType="vibration"
    title="COOL-001 / Vibration"
  />

  {/* PROCESSING UNIT */}
  <SensorTrendChart
    componentId="PROC-001"
    sensorType="temperature"
    title="PROC-001 / Temperature"
  />

  <SensorTrendChart
    componentId="PROC-001"
    sensorType="utilization"
    title="PROC-001 / Utilization"
  />

  {/* MONITORING UNIT */}
  <SensorTrendChart
    componentId="MON-001"
    sensorType="temperature"
    title="MON-001 / Temperature"
  />

  <SensorTrendChart
    componentId="MON-001"
    sensorType="signal_quality"
    title="MON-001 / Signal Quality"
  />

</div>

</div>

<div className="alarm-overview">
  <div className="health-heading">
    <p className="eyebrow">SYSTEM ALERTS</p>
    <h2>ALARM OVERVIEW</h2>
    <p>{totalAlarmCount} detected events</p>
    
  </div>

  <div className="alarm-grid">
  <button
  type="button"
  className="alarm-card critical"
  onClick={() => {
    setSeverityFilter('Critical')
    document.getElementById('anomaly-history')?.scrollIntoView({
      behavior: 'smooth',
      block: 'start',
    })
  }}
>
      <span>CRITICAL</span>
      <h3>{criticalCount}</h3>
      <p>Critical Events</p>
    </button>

    <button
  type="button"
  className="alarm-card warning"
  onClick={() => {
  setSeverityFilter('Warning')
  document.getElementById('anomaly-history')?.scrollIntoView({
    behavior: 'smooth',
    block: 'start',
  })
}}
>
      <span>WARNING</span>
      <h3>{warningCount}</h3>
      <p>Warning Events</p>
    </button>

   <button
  type="button"
  className="alarm-card review"
  onClick={() => {
  setSeverityFilter('Review')
  document.getElementById('anomaly-history')?.scrollIntoView({
    behavior: 'smooth',
    block: 'start',
  })
}}
>
  <span>REVIEW</span>
  <h3>{reviewCount}</h3>
  <p>Events to Review</p>
</button>
  </div>
</div>

<div className="anomaly-section" id="anomaly-history">
    {latestCriticalAlert && (
    <div className="latest-critical-alert">
      <div>
        <p className="eyebrow">LATEST CRITICAL ALERT</p>
        <h3>
          {getAnomalyClassification(latestCriticalAlert).description}
        </h3>
      </div>

      <div className="latest-alert-details">
        <span>COMPONENT</span>
        <strong>{latestCriticalAlert.component_id}</strong>

        <span>SENSOR</span>
        <strong>{latestCriticalAlert.sensor_type}</strong>

        <span>MEASURED VALUE</span>
        <strong>{latestCriticalAlert.measured_value.toFixed(2)}</strong>

        <span>ANOMALY SCORE</span>
        <strong>{latestCriticalAlert.anomaly_score.toFixed(4)}</strong>

        <span>DETECTED AT</span>
        <strong>
          {new Date(latestCriticalAlert.detected_at).toLocaleString('tr-TR')}
        </strong>
      </div>
    </div>
  )}
  <div className="health-heading">
    <p className="eyebrow">AI ANOMALY DETECTION</p>
    <h2>ANOMALY EVENT HISTORY</h2>
  </div>
<div className="anomaly-filters">
  <label htmlFor="severity-filter">FILTER BY SEVERITY</label>
  <div className="component-filter">
  <label htmlFor="component-filter">FILTER BY COMPONENT</label>
  <select
    id="component-filter"
    value={componentFilter}
    onChange={event => setComponentFilter(event.target.value)}
  >
    <option value="All">All Components</option>
    <option value="PSU-001">PSU-001</option>
    <option value="COOL-001">COOL-001</option>
    <option value="PROC-001">PROC-001</option>
    <option value="MON-001">MON-001</option>
  </select>
</div>
  <select
    id="severity-filter"
    value={severityFilter}
    onChange={event => setSeverityFilter(event.target.value)}
  >
    <option value="All">All Events</option>
    <option value="Critical">Critical</option>
    <option value="Warning">Warning</option>
    <option value="Review">Review</option>
  </select>
  <button
    type="button"
    className="clear-filters"
    onClick={() => {
      setSeverityFilter('All')
      setComponentFilter('All')
    }}
  >
    CLEAR FILTERS
  </button>
</div>
  <div className="anomaly-table-wrapper">
    <table className="anomaly-table">
      <thead>
        <tr>
          <th>COMPONENT</th>
<th>SENSOR</th>
<th>MEASURED VALUE</th>
<th>EVENT DESCRIPTION</th>
<th>SEVERITY</th>
<th>ALARM ACTION</th>
<th>ANOMALY SCORE</th>
<th>DETECTED AT</th>
        </tr>
      </thead>
      <tbody>
        {filteredAnomalyEvents.map((event) => (
          <tr key={event.anomaly_id}>
           <td>{event.component_id}</td>
<td>{event.sensor_type}</td>
<td>{event.measured_value.toFixed(2)}</td>
<td>{getAnomalyClassification(event).description}</td>
<td>
  <span className={`severity-badge ${getAnomalyClassification(event).severity.toLowerCase()}`}>
    {getAnomalyClassification(event).severity}
  </span>
</td>
<td>
  {event.status === 'New' && (
    <button
      onClick={() => updateAlarmStatus(event.anomaly_id, 'Acknowledged')}
    >
      Acknowledge
    </button>
  )}

  {event.status === 'Acknowledged' && (
    <button
      onClick={() => updateAlarmStatus(event.anomaly_id, 'Resolved')}
    >
      Resolve
    </button>
  )}

  {event.status === 'Resolved' && (
    <span>Resolved</span>
  )}
</td>
<td>{event.anomaly_score.toFixed(4)}</td>
<td>{new Date(event.detected_at).toLocaleString()}</td>
          </tr>
        ))}
      </tbody>
    </table>

    {anomalyEvents.length === 0 && (
      <p>No anomaly events available.</p>
    )}
  </div>
</div>
        <div className="bottom-grid">
          <div className="info-card">
            <p className="eyebrow">ASSET IDENTIFICATION</p>
            <h3>ESTU-001</h3>
            <p>Electronic Test Equipment</p>
          </div>
          <div className="info-card">
            <p className="eyebrow">MODEL STATUS</p>
            <h3>3D MODEL LOADED</h3>
            <p>GLB · Interactive visualization</p>
          </div>
        </div>
      </section>
    </main>
  )
}

useGLTF.preload('/models/ESTU_001_v03.glb')

export default App
