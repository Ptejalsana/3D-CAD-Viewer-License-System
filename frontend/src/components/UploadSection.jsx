import React from 'react';
import { Upload, Card, Typography, Progress, Button, Space, Badge } from 'antd';
import { InboxOutlined, DeleteOutlined, RocketOutlined, FileTextOutlined, CloseCircleOutlined, CloudUploadOutlined } from '@ant-design/icons';
import iconImage from '../assets/icon.png';

const { Dragger } = Upload;
const { Text, Title } = Typography;

const UploadSection = ({
  uploading,
  converting,
  queuedFiles,
  progress,
  uploadProps,
  clearQueue,
  removeFileFromQueue,
  handleConvertFiles,
}) => {
  return (
    <>
      {/* Style for animation */}
      <style>{`
        @keyframes bounce {
          0%, 100% {
            transform: translateY(0);
          }
          50% {
            transform: translateY(-12px);
          }
        }
        .bounce-icon {
          animation: bounce 2s ease-in-out infinite;
          display: inline-block;
          transform-origin: center;
        }
      `}</style>

      {/* Clear visible background */}
      <div style={{
        position: 'fixed',
        top: 0,
        left: 0,
        width: '100vw',
        height: '100vh',
        backgroundImage: `url(${iconImage})`,
        backgroundSize: 'cover',
        backgroundPosition: 'center',
        backgroundRepeat: 'no-repeat',
        zIndex: 0
      }} />
      
      <div style={{
        position: 'relative',
        width: '100%',
        height: '100%',
        minHeight: 0,
        display: 'flex',
        alignItems: 'flex-start',
        justifyContent: 'center',
        padding: 'clamp(12px, 3vh, 32px) clamp(12px, 3vw, 32px)',
        boxSizing: 'border-box',
        overflowY: 'auto',
        overflowX: 'hidden',
        WebkitOverflowScrolling: 'touch',
        zIndex: 1,
      }}>
        <Card
          style={{
            width: '100%',
            maxWidth: '950px',
            flexShrink: 0,
            borderRadius: '20px',
            boxShadow: '0 20px 60px rgba(0, 0, 0, 0.2)',
            background: 'linear-gradient(135deg, #ffffff 0%, #f8fffe 100%)',
            border: 'none'
          }}
          styles={{ body: { padding: 'clamp(16px, 3vw, 40px)' } }}
        >
          <Space direction="vertical" size="large" style={{ width: '100%' }}>
            {/* Modern Drag & Drop Area */}
            <Dragger 
              {...uploadProps}
              style={{
                border: 'none',
                borderRadius: '16px',
                background: 'linear-gradient(135deg, #ecfdf5 0%, #d1fae5 100%)',
                padding: 'clamp(18px, 4vh, 40px) clamp(16px, 3vw, 28px)',
                boxShadow: '0 8px 24px rgba(16, 185, 129, 0.15)',
                position: 'relative',
                overflow: 'hidden'
              }}
            >
              {/* Decorative elements */}
              <div style={{
                position: 'absolute',
                top: -50,
                right: -50,
                width: 200,
                height: 200,
                background: 'radial-gradient(circle, rgba(16, 185, 129, 0.1) 0%, transparent 70%)',
                borderRadius: '50%'
              }} />
              
              <div style={{ position: 'relative', zIndex: 1 }}>
                <div style={{
                  width: 80,
                  height: 80,
                  margin: '0 auto 20px',
                  background: 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
                  borderRadius: '20px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  boxShadow: '0 10px 30px rgba(16, 185, 129, 0.3)',
                  transform: 'rotate(-5deg)'
                }}>
                  <CloudUploadOutlined 
                    className="bounce-icon"
                    style={{ 
                      color: 'white', 
                      fontSize: '42px',
                      transform: 'rotate(5deg)'
                    }} 
                  />
                </div>
                
                <Title level={3} style={{ 
                  margin: '0 0 8px 0',
                  color: '#111827',
                  fontWeight: 700,
                  fontSize: '24px'
                }}>
                  Drop Your Files Here
                </Title>
                
                <Text style={{ 
                  fontSize: '15px', 
                  color: '#6b7280',
                  display: 'block',
                  marginBottom: '12px'
                }}>
                  or click to browse from your computer
                </Text>
                
                <div style={{
                  display: 'inline-block',
                  padding: '8px 20px',
                  background: 'rgba(16, 185, 129, 0.1)',
                  borderRadius: '20px',
                  fontSize: '13px',
                  color: '#059669',
                  fontWeight: 500
                }}>
                  IGES • STEP  • STL  • DXF • OBJ • WRL • 3MF • PLY • FBX • DAE
                </div>
              </div>
            </Dragger>

            {/* Modern Files List */}
            {queuedFiles.length > 0 && !converting && (
              <div style={{ marginTop: 24 }}>
                <div style={{ 
                  display: 'flex', 
                  justifyContent: 'space-between', 
                  alignItems: 'center', 
                  marginBottom: 24,
                  paddingBottom: 20,
                  borderBottom: '1px solid #e5e7eb'
                }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
                    <Badge 
                      count={queuedFiles.length} 
                      style={{ 
                        background: '#10b981',
                        fontWeight: 600,
                        boxShadow: '0 2px 8px rgba(16, 185, 129, 0.3)',
                        fontSize: '14px',
                        minWidth: '24px',
                        height: '24px',
                        lineHeight: '24px'
                      }}
                      offset={[-5, 5]}
                    >
                      <div style={{
                        width: 48,
                        height: 48,
                        background: 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
                        borderRadius: '12px',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center'
                      }}>
                        <FileTextOutlined style={{ color: 'white', fontSize: 22 }} />
                      </div>
                    </Badge>
                    <div style={{ marginLeft: '8px' }}>
                      <Text strong style={{ fontSize: 18, color: '#111827', display: 'block', lineHeight: '1.4' }}>
                        Ready to Convert
                      </Text>
                      <Text type="secondary" style={{ fontSize: 13 }}>
                        {queuedFiles.length} file{queuedFiles.length > 1 ? 's' : ''} selected
                      </Text>
                    </div>
                  </div>
                  <Button 
                    danger
                    icon={<DeleteOutlined />}
                    onClick={clearQueue}
                    style={{
                      borderRadius: '10px',
                      height: 40,
                      fontWeight: 500
                    }}
                  >
                    Clear All
                  </Button>
                </div>
                
                <div style={{ 
                  maxHeight: 'min(300px, 35vh)',
                  overflowY: 'auto',
                  marginBottom: 24,
                  paddingRight: 8
                }}>
                  <Space direction="vertical" style={{ width: '100%' }} size={12}>
                    {queuedFiles.map((file, index) => (
                      <div
                        key={index}
                        style={{
                          display: 'flex',
                          alignItems: 'center',
                          gap: '16px',
                          padding: '18px 20px',
                          background: 'white',
                          borderRadius: '12px',
                          border: '1px solid #e5e7eb',
                          transition: 'all 0.2s ease',
                          position: 'relative'
                        }}
                        onMouseEnter={(e) => {
                          e.currentTarget.style.backgroundColor = '#f9fafb';
                          e.currentTarget.style.borderColor = '#10b981';
                          e.currentTarget.style.transform = 'translateY(-2px)';
                          e.currentTarget.style.boxShadow = '0 4px 12px rgba(16, 185, 129, 0.1)';
                        }}
                        onMouseLeave={(e) => {
                          e.currentTarget.style.backgroundColor = 'white';
                          e.currentTarget.style.borderColor = '#e5e7eb';
                          e.currentTarget.style.transform = 'translateY(0)';
                          e.currentTarget.style.boxShadow = 'none';
                        }}
                      >
                        <div style={{
                          width: 40,
                          height: 40,
                          background: '#f0fdf4',
                          borderRadius: '8px',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center'
                        }}>
                          <FileTextOutlined style={{ fontSize: 20, color: '#10b981' }} />
                        </div>
                        
                        <div style={{ flex: 1, minWidth: 0 }}>
                          <Text style={{ 
                            fontSize: '14px',
                            fontWeight: 500,
                            color: '#111827',
                            display: 'block',
                            whiteSpace: 'nowrap',
                            overflow: 'hidden',
                            textOverflow: 'ellipsis'
                          }}>
                            {file.name}
                          </Text>
                          <Text type="secondary" style={{ fontSize: '12px' }}>
                            {(file.size / 1024 / 1024).toFixed(2)} MB
                          </Text>
                        </div>

                        <Button
                          type="text"
                          icon={<CloseCircleOutlined />}
                          onClick={() => removeFileFromQueue(index)}
                          style={{
                            border: 'none',
                            background: 'transparent',
                            color: '#9ca3af',
                            transition: 'color 0.2s ease',
                            padding: '4px 8px',
                            borderRadius: '6px'
                          }}
                          onMouseEnter={(e) => {
                            e.currentTarget.style.color = '#ef4444';
                            e.currentTarget.style.background = '#fee2e2';
                          }}
                          onMouseLeave={(e) => {
                            e.currentTarget.style.color = '#9ca3af';
                            e.currentTarget.style.background = 'transparent';
                          }}
                        />
                      </div>
                    ))}
                  </Space>
                </div>
                
                <Button
                  type="primary"
                  size="large"
                  icon={<RocketOutlined style={{ fontSize: 20 }} />}
                  onClick={handleConvertFiles}
                  disabled={uploading}
                  block
                  style={{ 
                    position: 'sticky',
                    bottom: 8,
                    zIndex: 2,
                    marginTop: 8,
                    background: 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
                    border: 'none',
                    borderRadius: '12px',
                    fontWeight: 600,
                    height: 56,
                    fontSize: 16,
                    boxShadow: '0 8px 20px rgba(16, 185, 129, 0.3)',
                    transition: 'all 0.3s ease'
                  }}
                  onMouseEnter={(e) => {
                    e.currentTarget.style.transform = 'translateY(-2px)';
                    e.currentTarget.style.boxShadow = '0 12px 28px rgba(16, 185, 129, 0.4)';
                  }}
                  onMouseLeave={(e) => {
                    e.currentTarget.style.transform = 'translateY(0)';
                    e.currentTarget.style.boxShadow = '0 8px 20px rgba(16, 185, 129, 0.3)';
                  }}
                >
                  Convert All Files Now
                </Button>
              </div>
            )}

            {/* Modern Progress */}
            {converting && (
              <div style={{ 
                marginTop: 24,
                padding: '30px',
                background: 'linear-gradient(135deg, #ecfdf5 0%, #d1fae5 100%)',
                borderRadius: '16px'
              }}>
                <Progress 
                  percent={progress} 
                  status="active"
                  strokeColor={{
                    '0%': '#10b981',
                    '100%': '#059669',
                  }}
                  size={12}
                  style={{ marginBottom: 16 }}
                />
                <Text strong style={{ 
                  fontSize: 16, 
                  display: 'block', 
                  textAlign: 'center',
                  color: '#059669'
                }}>
                  Converting {queuedFiles.length} file{queuedFiles.length > 1 ? 's' : ''}...
                </Text>
              </div>
            )}
          </Space>
        </Card>
      </div>
    </>
  );
};

export default UploadSection;
