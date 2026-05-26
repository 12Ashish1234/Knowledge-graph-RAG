'use client';

import React, { useState, useEffect, useRef } from 'react';
import { 
  ThemeProvider, 
  createTheme, 
  CssBaseline, 
  Box, 
  Grid, 
  Paper, 
  Typography, 
  TextField, 
  IconButton, 
  List, 
  ListItem, 
  ListItemButton, 
  ListItemIcon, 
  ListItemText, 
  Divider, 
  Chip, 
  Avatar, 
  CircularProgress,
  Stack
} from '@mui/material';
import { 
  Send as SendIcon, 
  Quiz as QuizIcon, 
  Dns as DnsIcon, 
  DeviceHub as DeviceHubIcon, 
  MenuBook as BookIcon,
  Timeline as PathIcon,
  CheckCircle as CheckedIcon,
  Error as ErrorIcon
} from '@mui/icons-material';

// Define a premium dark slate Material Design theme
const darkTheme = createTheme({
  palette: {
    mode: 'dark',
    primary: {
      main: '#6366f1', // Indigo
      light: '#818cf8',
      dark: '#4f46e5',
    },
    background: {
      default: '#0f172a', // Slate 900
      paper: '#1e293b',   // Slate 800
    },
    text: {
      primary: '#f8fafc',
      secondary: '#94a3b8',
    },
  },
  typography: {
    fontFamily: 'var(--font-sans), Roboto, Helvetica, Arial, sans-serif',
  },
  components: {
    MuiPaper: {
      styleOverrides: {
        root: {
          backgroundImage: 'none',
          borderRadius: 8,
        },
      },
    },
  },
});

const PRESETS = [
  {
    query: "Show signals mapping to etc_actuator_status",
    label: "Trace Signal Mappings",
    icon: <DnsIcon />
  },
  {
    query: "What functional safety requirements does ISO 26262 specify?",
    label: "Verify Compliance Speccing",
    icon: <BookIcon />
  },
  {
    query: "What is connected to DTC P2001?",
    label: "Explore DTC Connections",
    icon: <DeviceHubIcon />
  },
  {
    query: "Trace path from iso26262 to DTC P2119",
    label: "Multi-hop Dependency Path",
    icon: <PathIcon />
  }
];

export default function Home() {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: 'Hello! I am your Automotive Requirements GraphRAG Assistant. Ask me questions about signals, DTC codes, safety standards, or hardware configurations.',
      timestamp: ''
    }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [activePlan, setActivePlan] = useState(null);
  const [apiConnected, setApiConnected] = useState(false);
  
  const chatEndRef = useRef(null);

  // Fix hydration mismatch by setting initial timestamp on client
  useEffect(() => {
    setMessages(prev => {
      if (prev.length > 0 && !prev[0].timestamp) {
        const newMessages = [...prev];
        newMessages[0].timestamp = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        return newMessages;
      }
      return prev;
    });
  }, []);

  // Check backend server health status on load
  useEffect(() => {
    const checkConnection = async () => {
      try {
        const res = await fetch('http://127.0.0.1:5000/api/health');
        if (res.ok) {
          setApiConnected(true);
        } else {
          setApiConnected(false);
        }
      } catch (err) {
        setApiConnected(false);
      }
    };
    checkConnection();
    // Poll connection status every 10 seconds
    const interval = setInterval(checkConnection, 10000);
    return () => clearInterval(interval);
  }, []);

  // Autoscroll chat
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async (textToSend) => {
    const text = textToSend || input;
    if (!text.trim()) return;

    // Reset input if sent from text box
    if (!textToSend) {
      setInput('');
    }

    const timestamp = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    setMessages(prev => [...prev, { role: 'user', content: text, timestamp }]);
    setLoading(true);

    try {
      const response = await fetch('http://127.0.0.1:5000/api/query', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: text })
      });

      const data = await response.json();

      if (response.ok) {
        setMessages(prev => [...prev, {
          role: 'assistant',
          content: data.response,
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        }]);
        // Update the inspector panel details
        setActivePlan(data);
      } else {
        setMessages(prev => [...prev, {
          role: 'assistant',
          content: `Error: ${data.error || 'Server error occurred.'}`,
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        }]);
      }
    } catch (err) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: 'Error: Failed to connect to the backend server. Please verify that app.py is running on http://localhost:5000.',
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      }]);
    } finally {
      setLoading(false);
    }
  };

  // Safe client-side markdown renderer
  const renderMarkdown = (text) => {
    if (!text) return null;
    const parts = text.split(/(```[\s\S]*?```)/g);
    
    return parts.map((part, i) => {
      if (part.startsWith("```")) {
        const code = part.replace(/```[a-zA-Z]*\n?|```$/g, "");
        return (
          <Box 
            key={i} 
            component="pre" 
            sx={{ 
              bgcolor: '#0f172a', 
              color: '#38bdf8', 
              p: 1.5, 
              borderRadius: 1, 
              overflowX: 'auto',
              fontFamily: 'Courier New, monospace',
              fontSize: '0.8rem',
              my: 1,
              border: '1px solid #334155'
            }}
          >
            <code>{code}</code>
          </Box>
        );
      }

      const lines = part.split("\n");
      return lines.map((line, j) => {
        const formattedLine = line.split(/(\*\*.*?\*\*)/g).map((chunk, k) => {
          if (chunk.startsWith("**") && chunk.endsWith("**")) {
            return <strong key={k} style={{ color: '#818cf8' }}>{chunk.slice(2, -2)}</strong>;
          }
          return chunk;
        });

        if (line.trim().startsWith("* ") || line.trim().startsWith("- ")) {
          return (
            <Box key={j} component="li" sx={{ ml: 2, mb: 0.5 }}>
              <Typography variant="body2" component="span" sx={{ color: 'text.primary' }}>
                {formattedLine}
              </Typography>
            </Box>
          );
        }

        if (line.startsWith("|")) {
          return (
            <Typography key={j} variant="body2" sx={{ fontFamily: 'monospace', fontSize: '0.8rem', bgcolor: '#334155', p: 0.5, my: 0.2, color: '#f8fafc' }}>
              {formattedLine}
            </Typography>
          );
        }

        return (
          <Typography key={j} variant="body2" sx={{ mb: 1, color: 'text.primary', lineHeight: 1.5 }}>
            {formattedLine}
          </Typography>
        );
      });
    });
  };

  return (
    <ThemeProvider theme={darkTheme}>
      <CssBaseline />
      <Box sx={{ display: 'flex', height: '100vh', overflow: 'hidden', bgcolor: 'background.default' }}>
        
        {/* SIDEBAR PRESETS */}
        <Box sx={{ width: 280, borderRight: '1px solid #334155', display: 'flex', flexDirection: 'column', bgcolor: '#0b0f19' }}>
          <Box sx={{ p: 2, display: 'flex', alignItems: 'center', gap: 1 }}>
            <Box sx={{ bgcolor: 'primary.main', p: 1, borderRadius: 1.5, display: 'flex' }}>
              <QuizIcon sx={{ color: '#fff' }} />
            </Box>
            <Box>
              <Typography variant="subtitle1" fontWeight="bold">GraphRAG Demo</Typography>
              <Typography variant="caption" color="text.secondary">Automotive Spec Explorer</Typography>
            </Box>
          </Box>
          
          <Divider sx={{ borderColor: '#334155' }} />
          
          <Box sx={{ p: 2 }}>
            <Typography variant="caption" fontWeight="bold" color="primary.light" sx={{ textTransform: 'uppercase', letterSpacing: 1 }}>
              Preset Demo Queries
            </Typography>
          </Box>
          
          <List sx={{ px: 1, flexGrow: 1, overflowY: 'auto' }}>
            {PRESETS.map((preset, index) => (
              <ListItem key={index} disablePadding sx={{ mb: 1 }}>
                <ListItemButton 
                  onClick={() => handleSend(preset.query)}
                  disabled={loading}
                  sx={{ 
                    borderRadius: 2, 
                    border: '1px solid #1e293b',
                    '&:hover': { bgcolor: 'background.paper', borderColor: 'primary.main' }
                  }}
                >
                  <ListItemIcon sx={{ color: 'primary.light', minWidth: 40 }}>
                    {preset.icon}
                  </ListItemIcon>
                  <ListItemText 
                    primary={preset.label} 
                    secondary={preset.query} 
                    slotProps={{
                      primaryTypography: { variant: 'body2', fontWeight: 'medium' },
                      secondaryTypography: { variant: 'caption', noWrap: true, color: 'text.secondary' }
                    }}
                  />
                </ListItemButton>
              </ListItem>
            ))}
          </List>

          <Box sx={{ p: 2, borderTop: '1px solid #334155', bgcolor: '#080c14' }}>
            <Stack direction="row" spacing={1.5} sx={{ alignItems: 'center' }}>
              {apiConnected ? (
                <>
                  <CheckedIcon color="success" fontSize="small" />
                  <Typography variant="caption" color="success.main" fontWeight="medium">Backend Connected (Port 5000)</Typography>
                </>
              ) : (
                <>
                  <ErrorIcon color="error" fontSize="small" />
                  <Typography variant="caption" color="error.main" fontWeight="medium">Backend Offline (Port 5000)</Typography>
                </>
              )}
            </Stack>
          </Box>
        </Box>

        {/* CHAT INTERFACE PANEL */}
        <Box sx={{ flexGrow: 1, display: 'flex', flexDirection: 'column', height: '100%', position: 'relative' }}>
          
          {/* Header */}
          <Box sx={{ p: 2, borderBottom: '1px solid #334155', bgcolor: 'background.paper', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <Typography variant="subtitle1" fontWeight="bold">GraphRAG Agent Workspace</Typography>
            <Chip 
              label="Model: gemma4" 
              color="primary" 
              variant="outlined" 
              size="small" 
              sx={{ borderColor: 'primary.light', color: 'primary.light' }} 
            />
          </Box>

          {/* Chat Messages */}
          <Box sx={{ flexGrow: 1, p: 3, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: 2 }}>
            {messages.map((msg, index) => {
              const isUser = msg.role === 'user';
              return (
                <Box 
                  key={index}
                  sx={{ 
                    display: 'flex', 
                    justifyContent: isUser ? 'flex-end' : 'flex-start',
                    alignItems: 'flex-start',
                    gap: 1.5
                  }}
                >
                  {!isUser && (
                    <Avatar sx={{ bgcolor: 'primary.dark', width: 32, height: 32, fontSize: '0.85rem' }}>AI</Avatar>
                  )}
                  <Box sx={{ maxWidth: '75%' }}>
                    <Paper 
                      sx={{ 
                        p: 2, 
                        bgcolor: isUser ? 'primary.main' : 'background.paper',
                        color: '#fff',
                        border: isUser ? 'none' : '1px solid #334155',
                        borderRadius: isUser ? '16px 16px 2px 16px' : '16px 16px 16px 2px'
                      }}
                    >
                      {isUser ? (
                        <Typography variant="body2">{msg.content}</Typography>
                      ) : (
                        renderMarkdown(msg.content)
                      )}
                    </Paper>
                    <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mt: 0.5, textAlign: isUser ? 'right' : 'left' }}>
                      {msg.timestamp}
                    </Typography>
                  </Box>
                  {isUser && (
                    <Avatar sx={{ bgcolor: 'secondary.main', width: 32, height: 32, fontSize: '0.85rem' }}>ME</Avatar>
                  )}
                </Box>
              );
            })}

            {loading && (
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5 }}>
                <Avatar sx={{ bgcolor: 'primary.dark', width: 32, height: 32, fontSize: '0.85rem' }}>AI</Avatar>
                <Paper sx={{ p: 2, bgcolor: 'background.paper', border: '1px solid #334155', borderRadius: '16px 16px 16px 2px', display: 'flex', alignItems: 'center', gap: 1.5 }}>
                  <CircularProgress size={16} color="primary" />
                  <Typography variant="body2" color="text.secondary">Ollama reasoning...</Typography>
                </Paper>
              </Box>
            )}
            <div ref={chatEndRef} />
          </Box>

          {/* Chat Input */}
          <Box sx={{ p: 2, borderTop: '1px solid #334155', bgcolor: '#0b0f19' }}>
            <Stack direction="row" spacing={1}>
              <TextField 
                fullWidth
                placeholder="Ask about DTCs, safety documents, signals..."
                variant="outlined"
                size="medium"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleSend()}
                disabled={loading}
                sx={{ 
                  '& .MuiOutlinedInput-root': {
                    bgcolor: 'background.paper',
                    borderColor: '#334155',
                    borderRadius: 3,
                    '&:hover fieldset': { borderColor: 'primary.main' }
                  }
                }}
              />
              <IconButton 
                color="primary" 
                onClick={() => handleSend()} 
                disabled={loading || !input.trim()}
                sx={{ 
                  bgcolor: 'primary.main', 
                  color: '#fff', 
                  '&:hover': { bgcolor: 'primary.dark' },
                  '&.Mui-disabled': { bgcolor: 'action.disabledBackground', color: 'action.disabled' },
                  p: 1.5,
                  borderRadius: 3
                }}
              >
                <SendIcon />
              </IconButton>
            </Stack>
          </Box>
        </Box>

        {/* RELATIONAL INSPECTOR PANEL */}
        <Box sx={{ width: 380, borderLeft: '1px solid #334155', display: 'flex', flexDirection: 'column', bgcolor: '#0b0f19' }}>
          <Box sx={{ p: 2, borderBottom: '1px solid #334155', bgcolor: 'background.paper', display: 'flex', alignItems: 'center', gap: 1 }}>
            <DeviceHubIcon color="primary" />
            <Typography variant="subtitle2" fontWeight="bold">GraphRAG Agent Execution Plan</Typography>
          </Box>

          <Box sx={{ flexGrow: 1, p: 2, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: 2 }}>
            {activePlan ? (
              <>
                {/* Intent Strategy */}
                <Box>
                  <Typography variant="caption" color="text.secondary" fontWeight="bold" sx={{ display: 'block', mb: 1, textTransform: 'uppercase' }}>
                    Routing Intent Strategy
                  </Typography>
                  <Chip 
                    label={activePlan.intent === 'CYPHER' ? 'CYPHER (Topological Path)' : 'VECTOR (Semantic Lookup)'}
                    color={activePlan.intent === 'CYPHER' ? 'primary' : 'secondary'}
                    size="medium"
                  />
                </Box>

                {/* Cypher Query Generation */}
                {activePlan.intent === 'CYPHER' && activePlan.cypher_query && (
                  <Box>
                    <Typography variant="caption" color="text.secondary" fontWeight="bold" sx={{ display: 'block', mb: 1, textTransform: 'uppercase' }}>
                      Generated Cypher Query
                    </Typography>
                    <Box 
                      component="pre"
                      sx={{ 
                        p: 1.5, 
                        bgcolor: 'background.default', 
                        border: '1px solid #334155', 
                        borderRadius: 1.5, 
                        fontSize: '0.75rem', 
                        fontFamily: 'monospace', 
                        color: '#34d399', 
                        overflowX: 'auto',
                        whiteSpace: 'pre-wrap'
                      }}
                    >
                      {activePlan.cypher_query}
                    </Box>
                  </Box>
                )}

                {/* Graph results / Cypher Results */}
                {activePlan.intent === 'CYPHER' && activePlan.cypher_results && (
                  <Box>
                    <Typography variant="caption" color="text.secondary" fontWeight="bold" sx={{ display: 'block', mb: 1, textTransform: 'uppercase' }}>
                      Cypher Query Match Result
                    </Typography>
                    <Box 
                      component="pre"
                      sx={{ 
                        p: 1.5, 
                        bgcolor: 'background.default', 
                        border: '1px solid #334155', 
                        borderRadius: 1.5, 
                        fontSize: '0.7rem', 
                        fontFamily: 'monospace', 
                        color: '#94a3b8', 
                        maxHeight: 250,
                        overflowY: 'auto'
                      }}
                    >
                      {JSON.stringify(activePlan.cypher_results, null, 2)}
                    </Box>
                  </Box>
                )}

                {/* Vector Similarity Results */}
                {activePlan.vector_results && activePlan.vector_results.length > 0 && (
                  <Box>
                    <Typography variant="caption" color="text.secondary" fontWeight="bold" sx={{ display: 'block', mb: 1, textTransform: 'uppercase' }}>
                      Semantic Node Search Results (Local Vector Match)
                    </Typography>
                    <List disablePadding>
                      {activePlan.vector_results.map((item, index) => (
                        <Paper 
                          key={index} 
                          sx={{ 
                            p: 1.5, 
                            mb: 1.5, 
                            border: '1px solid #334155', 
                            bgcolor: 'background.default'
                          }}
                        >
                          <Stack direction="row" sx={{ justifyContent: 'space-between', alignItems: 'center', mb: 1 }}>
                            <Typography variant="caption" fontWeight="bold" color="primary.light">
                              {item.display_name}
                            </Typography>
                            <Chip 
                              label={`${(item.score * 100).toFixed(1)}%`} 
                              size="small" 
                              variant="outlined" 
                              sx={{ height: 18, fontSize: '0.65rem' }} 
                            />
                          </Stack>
                          <Typography variant="caption" color="text.secondary" sx={{ display: 'block', noWrap: true }}>
                            Label: {item.label} | ID: {item.id}
                          </Typography>
                          {item.text && (
                            <Typography variant="caption" color="text.secondary" sx={{ display: '-webkit-box', WebkitLineClamp: 3, WebkitBoxOrient: 'vertical', overflow: 'hidden', mt: 0.5, fontSize: '0.7rem' }}>
                              {item.text}
                            </Typography>
                          )}
                        </Paper>
                      ))}
                    </List>
                  </Box>
                )}
              </>
            ) : (
              <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', height: '100%', color: 'text.secondary', textAlign: 'center', py: 5 }}>
                <QuizIcon sx={{ fontSize: 40, mb: 1, color: 'text.secondary' }} />
                <Typography variant="body2">No query execution data available.</Typography>
                <Typography variant="caption" sx={{ mt: 0.5 }}>Preset or type a question to inspect the GraphRAG reasoning process.</Typography>
              </Box>
            )}
          </Box>
        </Box>

      </Box>
    </ThemeProvider>
  );
}
