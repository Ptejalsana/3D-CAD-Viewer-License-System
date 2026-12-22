import React, { useState } from 'react';
import { 
  Card, 
  Checkbox,
  InputNumber,
  Modal,
  Radio,
  Typography, 
  Space, 
  Slider, 
  Switch, 
  Button, 
  List, 
  Tag, 
  ColorPicker,
  Row,
  Col,
  Tooltip
} from 'antd';
import { 
  DownloadOutlined, 
  ReloadOutlined, 
  FileOutlined,
  CheckCircleFilled,
  BulbOutlined,
  EyeOutlined,
  ThunderboltOutlined,
  BgColorsOutlined,
  ZoomInOutlined,
  ZoomOutOutlined,
  FullscreenOutlined,
  ExpandAltOutlined,
  CompressOutlined,
  DownOutlined,
  UpOutlined
} from '@ant-design/icons';

const { Title, Text } = Typography;

const LIGHTING_THEMES = [
  { id: 'studio', name: 'Studio', keyColor: '#ffffff', fillColor: '#ffffff', rimColor: '#ffffff' },
  { id: 'warm', name: 'Warm', keyColor: '#ff6b35', fillColor: '#f7931e', rimColor: '#fdc830' },
  { id: 'cool', name: 'Cool', keyColor: '#4facfe', fillColor: '#00f2fe', rimColor: '#43e97b' },
  { id: 'sunset', name: 'Sunset', keyColor: '#ff6b35', fillColor: '#f093fb', rimColor: '#feca57' },
  { id: 'ocean', name: 'Ocean', keyColor: '#06b6d4', fillColor: '#0891b2', rimColor: '#a8c0ff' },
  { id: 'vibrant', name: 'Vibrant', keyColor: '#f72585', fillColor: '#7209b7', rimColor: '#3a0ca3' },
];

const VISUAL_STYLE_OPTIONS = [
  'shaded',
  'shaded_hidden_edges',
  'shaded_visible_edges_only',
  'wireframe',
  'wireframe_hidden_edges',
  'wireframe_visible_edges_only',
  'sketchy',
  'xray',
  'conceptual',
];

const VISUAL_STYLE_LABELS = {
  shaded: 'Shaded',
  shaded_hidden_edges: 'Shaded with Hidden Edges',
  shaded_visible_edges_only: 'Shaded with Visible Edges Only',
  wireframe: 'Wireframe',
  wireframe_hidden_edges: 'Wireframe with Hidden Edges',
  wireframe_visible_edges_only: 'Wireframe with Visible Edges Only',
  sketchy: 'Sketchy',
  xray: 'X-Ray',
  conceptual: 'Conceptual',
};

const styles = {
  card: { marginBottom: 16, borderRadius: '12px', border: '1px solid #e5e7eb', boxShadow: '0 2px 8px rgba(0, 0, 0, 0.04)', overflow: 'hidden' },
  cardHeader: { background: 'linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%)', borderRadius: '12px 12px 0 0', padding: '12px 18px', cursor: 'pointer' },
  iconBadge: { width: 34, height: 34, background: 'linear-gradient(135deg, #0284c7 0%, #0369a1 100%)', borderRadius: '8px', display: 'flex', alignItems: 'center', justifyContent: 'center' },
  sliderTrack: { background: 'linear-gradient(90deg, #0284c7, #0369a1)' },
  sliderHandle: { borderColor: '#0284c7' }
};

const SectionTitle = ({ icon: Icon, title, isCollapsed, onToggle }) => (
  <div 
    onClick={onToggle}
    style={{ 
      display: 'flex', 
      alignItems: 'center', 
      justifyContent: 'space-between',
      width: '100%',
      cursor: 'pointer',
      userSelect: 'none'
    }}
  >
    <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
      {React.createElement(Icon, { style: { color: '#0284c7', fontSize: 16 } })}
      <Text strong style={{ color: '#111827', fontSize: 14 }}>{title}</Text>
    </div>
    <span style={{ fontSize: 12, color: '#64748b', transition: 'transform 0.2s' }}>
      {isCollapsed ? <DownOutlined /> : <UpOutlined />}
    </span>
  </div>
);

const ControlPanel = ({
  models, selectedModelIndex, viewerToolbar, lightVisualization, litSideColor, shadowSideColor, lightAngle, selectedTheme,
  lights, materialProps, handleSelectModel, setLightVisualization, setLitSideColor, setShadowSideColor,
  handleRotationStart, setLightAngle, handleThemeChange, updateLight, setMaterialProps, handleDownload, handleReset,
  visualStyle, setVisualStyle, isRevolving, setIsRevolving, revolveAxis, onRevolveAxisChange, revolveSpeed, setRevolveSpeed,
  rotationAxisVector, centerOfExtents, onApplyRotationSettings,
  isFlyMode, onToggleFlyMode, flyStep, flySensitivity, flyAxisMode, flyAxisVector, onApplyFlySettings,
  resetView, handleZoomIn, handleZoomOut,
  isPanelExpanded = false,
  onTogglePanelExpand,
  onCollapsePanel
}) => {
  const [rotationSettingsOpen, setRotationSettingsOpen] = useState(false);
  const [draftAxis, setDraftAxis] = useState(rotationAxisVector);
  const [draftSpeed, setDraftSpeed] = useState(revolveSpeed);
  const [draftCenterOfExtents, setDraftCenterOfExtents] = useState(centerOfExtents);
  const axisIsValid = Math.hypot(draftAxis.x, draftAxis.y, draftAxis.z) > 0;
  const [flySettingsOpen, setFlySettingsOpen] = useState(false);
  const [draftFlyStep, setDraftFlyStep] = useState(flyStep);
  const [draftFlySensitivity, setDraftFlySensitivity] = useState(flySensitivity);
  const [draftFlyAxisMode, setDraftFlyAxisMode] = useState(flyAxisMode);
  const [draftFlyAxis, setDraftFlyAxis] = useState(flyAxisVector);
  const flyAxisIsValid = Math.hypot(draftFlyAxis.x, draftFlyAxis.y, draftFlyAxis.z) > 0;

  // Individual section collapse/expand state for screen control inside Lighting & Material
  const [collapsedSections, setCollapsedSections] = useState({});

  const toggleSection = (key) => {
    setCollapsedSections(prev => ({
      ...prev,
      [key]: !prev[key]
    }));
  };

  const collapseAllSections = () => {
    setCollapsedSections({
      visualStyle: true,
      revolve: true,
      fly: true,
      zoom: true,
      files: true,
      lightDirection: true,
      lightRotation: true,
      themes: true,
      lightControls: true,
      surface: true,
      views: true,
    });
  };

  const expandAllSections = () => {
    setCollapsedSections({});
  };

  const openRotationSettings = () => {
    setDraftAxis({ ...rotationAxisVector });
    setDraftSpeed(revolveSpeed);
    setDraftCenterOfExtents(centerOfExtents);
    setRotationSettingsOpen(true);
  };

  const applyRotationSettings = () => {
    if (!axisIsValid) return;
    onApplyRotationSettings({
      axisVector: draftAxis,
      speed: draftSpeed,
      centerOfExtents: draftCenterOfExtents,
    });
    setRotationSettingsOpen(false);
  };

  const openFlySettings = () => {
    setDraftFlyStep(flyStep);
    setDraftFlySensitivity(flySensitivity);
    setDraftFlyAxisMode(flyAxisMode);
    setDraftFlyAxis({ ...flyAxisVector });
    setFlySettingsOpen(true);
  };

  const applyFlySettings = () => {
    if (draftFlyAxisMode === 'custom' && !flyAxisIsValid) return;
    onApplyFlySettings({
      step: draftFlyStep,
      sensitivity: draftFlySensitivity,
      axisMode: draftFlyAxisMode,
      axisVector: draftFlyAxis,
    });
    setFlySettingsOpen(false);
  };

  return (
    <div className="control-panel" style={{ width: '100%', background: 'linear-gradient(180deg, #fafbfc 0%, #f3f4f6 100%)', display: 'flex', flexDirection: 'column', height: '100%', overflow: 'hidden' }}>
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
        
        {/* Header with Title and Screen Expand/Decrease Controls */}
        <div style={{ padding: '18px 20px', background: 'linear-gradient(135deg, #ffffff 0%, #f8fffe 100%)', boxShadow: '0 2px 8px rgba(0, 0, 0, 0.04)', borderBottom: '1px solid #e5e7eb', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <Title level={4} style={{ margin: 0, fontSize: '18px', fontWeight: 700, color: '#111827', display: 'flex', alignItems: 'center', gap: 10 }}>
            <div style={styles.iconBadge}><BgColorsOutlined style={{ color: 'white', fontSize: 17 }} /></div>
            Lighting & Material
          </Title>

          {/* Screen Controls for 3D Image & Lighting and Material Section */}
          <Space size={6}>
            {onTogglePanelExpand && (
              <Tooltip title={isPanelExpanded ? "Decrease Lighting & Material section" : "Expand Lighting & Material section"}>
                <Button
                  size="small"
                  icon={isPanelExpanded ? <CompressOutlined /> : <ExpandAltOutlined />}
                  onClick={onTogglePanelExpand}
                  style={{
                    borderRadius: 6,
                    fontSize: 12,
                    fontWeight: 600,
                    background: isPanelExpanded ? '#e0f2fe' : '#ffffff',
                    borderColor: isPanelExpanded ? '#0284c7' : '#cbd5e1',
                    color: isPanelExpanded ? '#0284c7' : '#334155'
                  }}
                >
                  {isPanelExpanded ? 'Decrease' : 'Expand'}
                </Button>
              </Tooltip>
            )}

            {onCollapsePanel && (
              <Tooltip title="Expand 3D Image (Hide Lighting & Material section)">
                <Button
                  size="small"
                  icon={<FullscreenOutlined />}
                  onClick={onCollapsePanel}
                  style={{
                    borderRadius: 6,
                    fontSize: 12,
                    fontWeight: 600,
                    background: '#ffffff',
                    borderColor: '#cbd5e1',
                    color: '#334155'
                  }}
                >
                  Expand 3D
                </Button>
              </Tooltip>
            )}
          </Space>
        </div>

        {/* Sub-header for controlling individual section expansion / decreasing */}
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '8px 20px', background: '#f8fafc', borderBottom: '1px solid #f1f5f9' }}>
          <Text type="secondary" style={{ fontSize: 11, fontWeight: 700, textTransform: 'uppercase', letterSpacing: 0.5, color: '#64748b' }}>
            Sections Control
          </Text>
          <Space size={8}>
            <Button size="small" type="link" onClick={expandAllSections} style={{ fontSize: 11, padding: 0, height: 'auto', color: '#0284c7', fontWeight: 600 }}>
              Expand All
            </Button>
            <span style={{ color: '#cbd5e1' }}>|</span>
            <Button size="small" type="link" onClick={collapseAllSections} style={{ fontSize: 11, padding: 0, height: 'auto', color: '#64748b', fontWeight: 600 }}>
              Decrease All
            </Button>
          </Space>
        </div>

        <div style={{ flex: 1, overflowY: 'auto', overflowX: 'hidden', padding: '16px 20px' }}>
          <div>
            {/* Visual Style Card */}
            <Card 
              title={<SectionTitle icon={BgColorsOutlined} title="Visual Style" isCollapsed={collapsedSections['visualStyle']} onToggle={() => toggleSection('visualStyle')} />} 
              style={styles.card} 
              styles={{ header: styles.cardHeader, body: { padding: '16px', display: collapsedSections['visualStyle'] ? 'none' : 'block' } }}
            >
              <Space direction="vertical" style={{ width: '100%' }} size="middle">
                <Text type="secondary" style={{ fontSize: 13, fontWeight: 500 }}>Display Mode</Text>
                <select
                  value={visualStyle}
                  onChange={(event) => setVisualStyle(event.target.value)}
                  style={{
                    width: '100%',
                    padding: '10px 12px',
                    borderRadius: '10px',
                    border: '1px solid #d1d5db',
                    background: '#ffffff',
                    fontSize: '14px',
                    color: '#111827',
                    outline: 'none',
                  }}
                >
                  {VISUAL_STYLE_OPTIONS.map((option) => (
                    <option key={option} value={option}>
                      {VISUAL_STYLE_LABELS[option]}
                    </option>
                  ))}
                </select>
              </Space>
            </Card>

            {/* Revolve Card */}
            <Card 
              title={<SectionTitle icon={BulbOutlined} title="Revolve" isCollapsed={collapsedSections['revolve']} onToggle={() => toggleSection('revolve')} />} 
              style={styles.card} 
              styles={{ header: styles.cardHeader, body: { padding: '16px', display: collapsedSections['revolve'] ? 'none' : 'block' } }}
            >
              <Space direction="vertical" style={{ width: '100%' }} size="middle">
                <Button
                  type={isRevolving ? 'default' : 'primary'}
                  onClick={() => setIsRevolving((value) => !value)}
                  block
                  size="large"
                  style={{
                    height: '46px',
                    borderRadius: '10px',
                    fontWeight: 600,
                    ...(isRevolving ? { borderColor: '#0284c7', color: '#0284c7' } : { background: 'linear-gradient(135deg, #0284c7 0%, #0369a1 100%)', border: 'none' }),
                  }}
                >
                  {isRevolving ? 'Stop Revolve' : 'Start Revolve'}
                </Button>

                <Space direction="vertical" style={{ width: '100%' }} size={8}>
                  <Text type="secondary" style={{ fontSize: 13, fontWeight: 500 }}>Axis</Text>
                  <select
                    value={revolveAxis}
                    onChange={(event) => onRevolveAxisChange(event.target.value)}
                    style={{
                      width: '100%',
                      padding: '10px 12px',
                      borderRadius: '10px',
                      border: '1px solid #d1d5db',
                      background: '#ffffff',
                      fontSize: '14px',
                      color: '#111827',
                    }}
                  >
                    <option value="X">X Axis</option>
                    <option value="Y">Y Axis</option>
                    <option value="Z">Z Axis</option>
                    <option value="custom">Custom Axis</option>
                  </select>
                </Space>

                <Space direction="vertical" style={{ width: '100%' }} size={8}>
                  <Text type="secondary" style={{ fontSize: 13, fontWeight: 500 }}>
                    Speed: {Number(revolveSpeed).toFixed(3)}
                  </Text>
                  <input
                    type="range"
                    min={-0.08}
                    max={0.08}
                    step={0.001}
                    value={revolveSpeed}
                    onChange={(event) => setRevolveSpeed(Number(event.target.value))}
                    style={{ width: '100%' }}
                  />
                </Space>

                <Button block icon={<ReloadOutlined />} onClick={openRotationSettings}>
                  Rotation Settings
                </Button>
              </Space>
            </Card>

            {/* Fly Card */}
            <Card 
              title={<SectionTitle icon={ThunderboltOutlined} title="Fly" isCollapsed={collapsedSections['fly']} onToggle={() => toggleSection('fly')} />} 
              style={styles.card} 
              styles={{ header: styles.cardHeader, body: { padding: '16px', display: collapsedSections['fly'] ? 'none' : 'block' } }}
            >
              <Space direction="vertical" style={{ width: '100%' }} size="middle">
                <Button type={isFlyMode ? 'primary' : 'default'} block onClick={onToggleFlyMode}>
                  {isFlyMode ? 'Exit Fly Mode' : 'Start Fly Mode'}
                </Button>
                <Button block onClick={openFlySettings}>Fly Settings</Button>
              </Space>
            </Card>

            {/* Zoom Card */}
            <Card 
              title={<SectionTitle icon={ZoomInOutlined} title="Zoom" isCollapsed={collapsedSections['zoom']} onToggle={() => toggleSection('zoom')} />} 
              style={styles.card} 
              styles={{ header: styles.cardHeader, body: { padding: '16px', display: collapsedSections['zoom'] ? 'none' : 'block' } }}
            >
              <Space style={{ width: '100%' }} size="middle">
                <Button
                  aria-label="Zoom out"
                  title="Zoom Out"
                  onClick={handleZoomOut}
                  icon={<ZoomOutOutlined />}
                  style={{ flex: 1, height: '44px', fontSize: '20px', fontWeight: 700, color: '#0284c7', borderColor: '#0284c7' }}
                >
                  -
                </Button>
                <Button
                  aria-label="Zoom in"
                  title="Zoom In"
                  onClick={handleZoomIn}
                  icon={<ZoomInOutlined />}
                  style={{ flex: 1, height: '44px', fontSize: '20px', fontWeight: 700, color: '#0284c7', borderColor: '#0284c7' }}
                >
                  +
                </Button>
              </Space>
            </Card>

            {/* Converted Files Card */}
            {models.length > 1 && (
              <Card 
                title={<SectionTitle icon={FileOutlined} title={`Converted Files (${models.length})`} isCollapsed={collapsedSections['files']} onToggle={() => toggleSection('files')} />} 
                style={styles.card} 
                styles={{ header: styles.cardHeader, body: { padding: '16px', display: collapsedSections['files'] ? 'none' : 'block' } }}
              >
                <List size="small" dataSource={models} renderItem={(model, index) => (
                  <List.Item onClick={() => handleSelectModel(index)} style={{
                    cursor: 'pointer', padding: '14px 16px', background: selectedModelIndex === index ? 'linear-gradient(135deg, #e0f2fe 0%, #bae6fd 100%)' : 'white',
                    border: selectedModelIndex === index ? '2px solid #0284c7' : '1px solid #f0f0f0', borderRadius: '10px', marginBottom: '10px',
                    transition: 'all 0.3s ease', boxShadow: selectedModelIndex === index ? '0 4px 12px rgba(2, 132, 199, 0.15)' : 'none'
                  }}>
                    <List.Item.Meta
                      avatar={<div style={{ width: 40, height: 40, background: selectedModelIndex === index ? '#0284c7' : '#f0f9ff', borderRadius: '8px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                        <FileOutlined style={{ fontSize: 20, color: selectedModelIndex === index ? 'white' : '#0284c7' }} />
                      </div>}
                      title={<Text strong style={{ fontSize: 14 }}>{model.filename}</Text>}
                      description={<Text type="secondary" style={{ fontSize: 12 }}>{model.conversion_time}</Text>}
                    />
                    {selectedModelIndex === index && <CheckCircleFilled style={{ color: '#0284c7', fontSize: 22 }} />}
                  </List.Item>
                )} />
              </Card>
            )}
            
            {/* Light Direction Card */}
            <Card 
              title={<SectionTitle icon={BulbOutlined} title="Light Direction" isCollapsed={collapsedSections['lightDirection']} onToggle={() => toggleSection('lightDirection')} />} 
              style={styles.card} 
              styles={{ header: styles.cardHeader, body: { padding: '20px', display: collapsedSections['lightDirection'] ? 'none' : 'block' } }}
            >
              <Space direction="vertical" style={{ width: '100%' }} size="middle">
                <div style={{ display: 'flex', alignItems: 'center', gap: 12, padding: '12px 16px', background: 'white', borderRadius: '10px', border: '1px solid #e5e7eb' }}>
                  <Switch checked={lightVisualization} onChange={setLightVisualization} style={{ background: lightVisualization ? '#0284c7' : undefined }} />
                  <Text style={{ fontWeight: 500 }}>Show Light Direction</Text>
                </div>
                {lightVisualization && (
                  <>
                    <Space direction="vertical" style={{ width: '100%' }} size="small">
                      <Text type="secondary" style={{ fontSize: 13, fontWeight: 500 }}>Lit Side Color</Text>
                      <ColorPicker value={litSideColor} onChange={(color) => setLitSideColor(color.toHexString())} showText size="large" style={{ width: '100%' }} />
                    </Space>
                    <Space direction="vertical" style={{ width: '100%' }} size="small">
                      <Text type="secondary" style={{ fontSize: 13, fontWeight: 500 }}>Shadow Side Color</Text>
                      <ColorPicker value={shadowSideColor} onChange={(color) => setShadowSideColor(color.toHexString())} showText size="large" style={{ width: '100%' }} />
                    </Space>
                  </>
                )}
              </Space>
            </Card>

            {/* Light Rotation Card */}
            <Card 
              title={<SectionTitle icon={ThunderboltOutlined} title="Light Rotation" isCollapsed={collapsedSections['lightRotation']} onToggle={() => toggleSection('lightRotation')} />} 
              style={styles.card} 
              styles={{ header: styles.cardHeader, body: { padding: '20px', display: collapsedSections['lightRotation'] ? 'none' : 'block' } }}
            >
              <Space direction="vertical" style={{ width: '100%' }} size="large">
                <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', padding: '24px', background: 'linear-gradient(135deg, #f9fafb 0%, #f3f4f6 100%)', borderRadius: '12px', border: '1px solid #e5e7eb' }}>
                  <div onMouseDown={handleRotationStart} style={{ position: 'relative', width: '180px', height: '180px', display: 'flex', alignItems: 'center', justifyContent: 'center', cursor: 'grab', userSelect: 'none', marginBottom: '20px' }}>
                    <div style={{ position: 'absolute', width: '160px', height: '160px', border: '3px solid #d1d5db', borderRadius: '50%', boxShadow: 'inset 0 2px 8px rgba(0, 0, 0, 0.05)' }}></div>
                    <div style={{ position: 'absolute', width: '100%', height: '100%', transformOrigin: 'center', transform: `rotate(${-lightAngle}deg)`, pointerEvents: 'none' }}>
                      <div style={{ position: 'absolute', top: 0, left: '50%', transform: 'translateX(-50%)', fontSize: '36px', filter: 'drop-shadow(0 4px 8px rgba(0, 0, 0, 0.2))' }}>☀️</div>
                    </div>
                    <div style={{ position: 'absolute', width: '72px', height: '72px', background: 'linear-gradient(135deg, #0284c7, #0369a1)', borderRadius: '50%', boxShadow: '0 4px 12px rgba(2, 132, 199, 0.3)' }}></div>
                  </div>
                  <Tag color="processing" style={{ fontSize: '16px', padding: '8px 22px', fontWeight: 700, borderRadius: '20px', border: 'none', background: '#0284c7', color: '#fff' }}>{lightAngle}°</Tag>
                </div>
                <Space direction="vertical" style={{ width: '100%' }}>
                  <Text type="secondary" style={{ fontSize: 14, fontWeight: 500 }}>Angle: {lightAngle}°</Text>
                  <Slider min={0} max={360} value={lightAngle} onChange={setLightAngle} tooltip={{ formatter: (v) => `${v}°` }} trackStyle={styles.sliderTrack} handleStyle={styles.sliderHandle} />
                </Space>
              </Space>
            </Card>

            {/* Lighting Themes Card */}
            <Card 
              title={<SectionTitle icon={BgColorsOutlined} title="Lighting Themes" isCollapsed={collapsedSections['themes']} onToggle={() => toggleSection('themes')} />} 
              style={styles.card} 
              styles={{ header: styles.cardHeader, body: { padding: '16px', display: collapsedSections['themes'] ? 'none' : 'block' } }}
            >
              <Row gutter={[10, 10]}>
                {LIGHTING_THEMES.map(theme => (
                  <Col span={8} key={theme.id}>
                    <Card hoverable onClick={() => handleThemeChange(theme)} style={{
                      textAlign: 'center', border: selectedTheme === theme.id ? '2px solid #0284c7' : '1px solid #e5e7eb',
                      background: selectedTheme === theme.id ? 'linear-gradient(135deg, #e0f2fe 0%, #bae6fd 100%)' : 'white',
                      boxShadow: selectedTheme === theme.id ? '0 4px 12px rgba(2, 132, 199, 0.2)' : 'none', borderRadius: '10px', transition: 'all 0.3s ease'
                    }} styles={{ body: { padding: '12px' } }}>
                      <Space direction="vertical" align="center" style={{ width: '100%' }} size={6}>
                        <Space size={4}>
                          {[theme.keyColor, theme.fillColor, theme.rimColor].map((color, i) => (
                            <div key={i} style={{ width: '18px', height: '18px', borderRadius: '4px', background: color, border: '2px solid white', boxShadow: '0 2px 4px rgba(0, 0, 0, 0.1)' }} />
                          ))}
                        </Space>
                        <Text style={{ fontSize: 12, fontWeight: 600 }}>{theme.name}</Text>
                      </Space>
                    </Card>
                  </Col>
                ))}
              </Row>
            </Card>

            {/* Light Controls Card */}
            <Card 
              title={<SectionTitle icon={BulbOutlined} title="Light Controls" isCollapsed={collapsedSections['lightControls']} onToggle={() => toggleSection('lightControls')} />} 
              style={styles.card} 
              styles={{ header: styles.cardHeader, body: { padding: '16px', display: collapsedSections['lightControls'] ? 'none' : 'block' } }}
            >
              <Space direction="vertical" style={{ width: '100%' }} size={12}>
                {lights.map((light) => (
                  <div key={light.id} style={{ padding: '16px', background: 'white', borderRadius: '10px', border: '1px solid #e5e7eb' }}>
                    <Space direction="vertical" style={{ width: '100%' }} size={12}>
                      <Space align="center">
                        <div style={{ width: '18px', height: '18px', borderRadius: '50%', background: light.color, border: '3px solid white', boxShadow: '0 2px 6px rgba(0, 0, 0, 0.2)' }} />
                        <Text strong style={{ fontSize: 15 }}>{light.name}</Text>
                      </Space>
                      <div>
                        <Text type="secondary" style={{ fontSize: 14, fontWeight: 500 }}>Intensity: {Math.round(light.intensity * 100)}%</Text>
                        <Slider min={0} max={300} value={light.intensity * 100} onChange={(v) => updateLight(light.id, 'intensity', v / 100)} 
                          tooltip={{ formatter: (v) => `${Math.round(v)}%` }} trackStyle={styles.sliderTrack} handleStyle={styles.sliderHandle} />
                      </div>
                    </Space>
                  </div>
                ))}
              </Space>
            </Card>

            {/* Surface Properties Card */}
            <Card 
              title={<SectionTitle icon={BgColorsOutlined} title="Surface Properties" isCollapsed={collapsedSections['surface']} onToggle={() => toggleSection('surface')} />} 
              style={styles.card} 
              styles={{ header: styles.cardHeader, body: { padding: '20px', display: collapsedSections['surface'] ? 'none' : 'block' } }}
            >
              <Space direction="vertical" style={{ width: '100%' }} size="middle">
                {[
                  { key: 'roughness', label: 'Surface Roughness' },
                  { key: 'metalness', label: 'Metallic Reflection' }
                ].map(prop => (
                  <Space key={prop.key} direction="vertical" style={{ width: '100%' }}>
                    <Text type="secondary" style={{ fontSize: 14, fontWeight: 500 }}>{prop.label}: {Math.round(materialProps[prop.key] * 100)}%</Text>
                    <Slider min={0} max={100} value={materialProps[prop.key] * 100} onChange={(v) => setMaterialProps(prev => ({ ...prev, [prop.key]: v / 100 }))}
                      tooltip={{ formatter: (v) => `${Math.round(v)}%` }} trackStyle={styles.sliderTrack} handleStyle={styles.sliderHandle} />
                  </Space>
                ))}
              </Space>
            </Card>
          </div>

          {/* View Controls Card */}
          <Card 
            title={<SectionTitle icon={EyeOutlined} title="View Controls" isCollapsed={collapsedSections['views']} onToggle={() => toggleSection('views')} />} 
            style={styles.card} 
            styles={{ header: styles.cardHeader, body: { padding: '16px', display: collapsedSections['views'] ? 'none' : 'block' } }}
          >
            {viewerToolbar}
          </Card>
        </div>
      </div>

      <div style={{ padding: '18px 20px', borderTop: '1px solid #e5e7eb', background: 'linear-gradient(135deg, #ffffff 0%, #f8fffe 100%)', boxShadow: '0 -4px 20px rgba(0, 0, 0, 0.06)' }}>
        <Space direction="vertical" style={{ width: '100%' }} size={10}>
          {[
            { icon: DownloadOutlined, text: 'Download GLB', onClick: handleDownload, primary: true },
            { icon: ReloadOutlined, text: 'Reset View', onClick: resetView, primary: false },
            { icon: ReloadOutlined, text: 'Convert Another', onClick: handleReset, primary: false }
          ].map((btn, i) => (
            <Button key={i} type={btn.primary ? 'primary' : 'default'} size="large" block icon={<btn.icon style={{ fontSize: 18 }} />} onClick={btn.onClick}
              style={{
                height: '46px', fontSize: '15px', fontWeight: 600, borderRadius: '10px', transition: 'all 0.3s ease',
                ...(btn.primary ? { background: 'linear-gradient(135deg, #0284c7 0%, #0369a1 100%)', border: 'none', boxShadow: '0 4px 14px rgba(2, 132, 199, 0.35)', color: '#fff' }
                  : { color: '#0284c7', borderColor: '#0284c7', borderWidth: '1.5px', background: 'white' })
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.transform = 'translateY(-2px)';
                e.currentTarget.style.boxShadow = btn.primary ? '0 8px 20px rgba(2, 132, 199, 0.4)' : 'none';
                if (!btn.primary) e.currentTarget.style.background = '#f0f9ff';
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.transform = 'translateY(0)';
                e.currentTarget.style.boxShadow = btn.primary ? '0 4px 14px rgba(2, 132, 199, 0.35)' : 'none';
                if (!btn.primary) e.currentTarget.style.background = 'white';
              }}
            >
              {btn.text}
            </Button>
          ))}
        </Space>
      </div>

      <Modal
        title={<Space><ReloadOutlined />Rotation settings</Space>}
        open={rotationSettingsOpen}
        onCancel={() => setRotationSettingsOpen(false)}
        onOk={applyRotationSettings}
        okText="Ok"
        cancelText="Cancel"
        okButtonProps={{ disabled: !axisIsValid }}
        width={340}
      >
        <Space direction="vertical" size="middle" style={{ width: '100%' }}>
          {['x', 'y', 'z'].map((axis) => (
            <div key={axis} style={{ display: 'grid', gridTemplateColumns: '48px 1fr', alignItems: 'center', gap: 12 }}>
              <Text>{axis.toUpperCase()}:</Text>
              <InputNumber
                aria-label={`${axis.toUpperCase()} rotation axis value`}
                value={draftAxis[axis]}
                onChange={(value) => setDraftAxis((current) => ({ ...current, [axis]: value ?? 0 }))}
                step={0.1}
                style={{ width: '100%' }}
              />
            </div>
          ))}
          <div>
            <Text>Speed: {Number(draftSpeed).toFixed(3)}</Text>
            <Slider
              min={-0.08}
              max={0.08}
              step={0.001}
              value={draftSpeed}
              onChange={setDraftSpeed}
              tooltip={{ formatter: (value) => Number(value).toFixed(3) }}
              trackStyle={styles.sliderTrack}
              handleStyle={styles.sliderHandle}
            />
          </div>
          <Checkbox checked={draftCenterOfExtents} onChange={(event) => setDraftCenterOfExtents(event.target.checked)}>
            Center of extents as target
          </Checkbox>
        </Space>
      </Modal>

      <Modal
        title={<Space><ThunderboltOutlined />Fly settings</Space>}
        open={flySettingsOpen}
        onCancel={() => setFlySettingsOpen(false)}
        onOk={applyFlySettings}
        okText="Ok"
        cancelText="Cancel"
        okButtonProps={{ disabled: draftFlyAxisMode === 'custom' && !flyAxisIsValid }}
        width={620}
      >
        <Space direction="vertical" size="middle" style={{ width: '100%' }}>
          <div style={{ display: 'grid', gridTemplateColumns: 'minmax(130px, 1fr) minmax(180px, 1fr)', gap: '12px', alignItems: 'center' }}>
            <Text>Step:</Text>
            <InputNumber min={0.01} max={100} step={0.05} precision={3} value={draftFlyStep} onChange={(value) => setDraftFlyStep(value ?? 1.05)} style={{ width: '100%' }} />
            <Text>Mouse sensitivity:</Text>
            <InputNumber min={0.00001} max={0.01} step={0.00005} precision={5} value={draftFlySensitivity} onChange={(value) => setDraftFlySensitivity(value ?? 0.0005)} style={{ width: '100%' }} />
          </div>
          <fieldset style={{ border: '1px solid #d9d9d9', padding: '12px 16px' }}>
            <legend>Axis</legend>
            <Space direction="vertical" style={{ width: '100%' }}>
              <Radio.Group value={draftFlyAxisMode} onChange={(event) => setDraftFlyAxisMode(event.target.value)}>
                <Space direction="vertical">
                  <Radio value="up">According Up</Radio>
                  <Radio value="custom">Custom</Radio>
                </Space>
              </Radio.Group>
              {draftFlyAxisMode === 'custom' && (
                <div style={{ display: 'grid', gridTemplateColumns: 'auto minmax(70px, 1fr) auto minmax(70px, 1fr) auto minmax(70px, 1fr)', gap: 8, alignItems: 'center' }}>
                  {['x', 'y', 'z'].map((axis) => (
                    <React.Fragment key={axis}>
                      <Text>{axis.toUpperCase()}:</Text>
                      <InputNumber
                        aria-label={`${axis.toUpperCase()} fly axis value`}
                        precision={3}
                        step={0.1}
                        value={draftFlyAxis[axis]}
                        onChange={(value) => setDraftFlyAxis((current) => ({ ...current, [axis]: value ?? 0 }))}
                        style={{ width: '100%' }}
                      />
                    </React.Fragment>
                  ))}
                </div>
              )}
              <Button danger onClick={() => {
                setDraftFlyStep(1.05);
                setDraftFlySensitivity(0.0005);
                setDraftFlyAxisMode('custom');
                setDraftFlyAxis({ x: 0, y: 0, z: 1 });
              }}>Reset</Button>
            </Space>
          </fieldset>
        </Space>
      </Modal>
    </div>
  );
};

export default ControlPanel;
