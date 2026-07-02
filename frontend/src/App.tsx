import { BrowserRouter as Router, Routes, Route, Outlet, Link } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { LayoutDashboard, Users, FileText, BarChart, Settings, UploadCloud } from "lucide-react";

import Landing from "@/pages/Landing";
import Dashboard from "@/pages/Dashboard";
import Candidates from "@/pages/Candidates";
import CandidateDetails from "@/pages/CandidateDetails";
import Comparison from "@/pages/Comparison";
import Analytics from "@/pages/Analytics";
import UploadDataset from "@/pages/UploadDataset";
import UploadJD from "@/pages/UploadJD";
import Login from "@/pages/Login";
import { AuthProvider, useAuth } from "@/context/AuthContext";
import { Navigate } from "react-router-dom";

const SettingsPage = () => <div className="p-8 text-muted-foreground animate-in fade-in duration-500">Settings and System Config</div>

// Protected Route Component
const ProtectedRoute = ({ children }: { children: React.ReactNode }) => {
    const { token, isLoading } = useAuth();
    if (isLoading) return <div className="min-h-screen flex items-center justify-center bg-background"><div className="w-8 h-8 rounded-full border-4 border-primary border-t-transparent animate-spin" /></div>;
    if (!token) return <Navigate to="/login" replace />;
    return <>{children}</>;
};

// Query Client setup
const queryClient = new QueryClient();

function MainLayout() {
    return (
        <div className="flex min-h-screen flex-col bg-background text-foreground dark">
            {/* Top Navigation */}
            <header className="sticky top-0 z-40 border-b border-border/40 bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
                <div className="container flex h-14 max-w-screen-2xl items-center pb-0 pl-4 justify-between w-full">
                    <div className="flex items-center">
                        <Link to="/" className="mr-6 flex items-center space-x-2">
                            <span className="font-bold border border-primary/20 px-2 py-1 rounded bg-primary/10 tracking-wider">TalentLens</span>
                        </Link>
                        <nav className="flex items-center space-x-6 text-sm font-medium">
                            <Link to="/app" className="transition-colors hover:text-foreground/80 text-foreground/60">Dashboard</Link>
                            <Link to="/app/candidates" className="transition-colors hover:text-foreground/80 text-foreground/60">Candidates</Link>
                            <Link to="/app/compare" className="transition-colors hover:text-foreground/80 text-foreground/60">Comparison</Link>
                            <Link to="/app/analytics" className="transition-colors hover:text-foreground/80 text-foreground/60">Analytics</Link>
                        </nav>
                    </div>
                </div>
            </header>
            {/* Sidebar + Content */}
            <div className="container flex-1 items-start md:grid md:grid-cols-[220px_minmax(0,1fr)] md:gap-6 lg:grid-cols-[240px_minmax(0,1fr)] lg:gap-10 p-0 max-w-full">
                <aside className="fixed top-14 z-30 -ml-2 hidden h-[calc(100vh-3.5rem)] w-full shrink-0 md:sticky md:block px-4 py-6 border-r border-border/40">
                    <div className="flex flex-col space-y-4">
                        <div className="pb-4">
                            <h4 className="mb-1 rounded-md px-2 py-1 text-sm font-semibold">Workspace</h4>
                            <div className="grid grid-flow-row auto-rows-max text-sm gap-1 pt-1">
                                <Link to="/app" className="flex items-center space-x-2 px-2 py-1.5 text-muted-foreground hover:bg-muted/50 rounded-md transition-colors"><LayoutDashboard size={16} /><span>Overview</span></Link>
                                <Link to="/app/upload/dataset" className="flex items-center space-x-2 px-2 py-1.5 text-muted-foreground hover:bg-muted/50 rounded-md transition-colors"><UploadCloud size={16} /><span>Upload Data</span></Link>
                                <Link to="/app/upload/jd" className="flex items-center space-x-2 px-2 py-1.5 text-muted-foreground hover:bg-muted/50 rounded-md transition-colors"><FileText size={16} /><span>Upload JD</span></Link>
                            </div>
                        </div>
                        <div className="pb-4 border-t border-border/40 pt-4">
                            <h4 className="mb-1 rounded-md px-2 py-1 text-sm font-semibold">Evaluation</h4>
                            <div className="grid grid-flow-row auto-rows-max text-sm gap-1 pt-1">
                                <Link to="/app/candidates" className="flex items-center space-x-2 px-2 py-1.5 text-muted-foreground hover:bg-muted/50 rounded-md transition-colors"><Users size={16} /><span>Rankings</span></Link>
                                <Link to="/app/analytics" className="flex items-center space-x-2 px-2 py-1.5 text-muted-foreground hover:bg-muted/50 rounded-md transition-colors"><BarChart size={16} /><span>Analytics</span></Link>
                                <Link to="/app/settings" className="flex items-center space-x-2 px-2 py-1.5 text-muted-foreground hover:bg-muted/50 rounded-md transition-colors"><Settings size={16} /><span>Settings</span></Link>
                            </div>
                        </div>
                    </div>
                </aside>
                <main className="relative py-6 lg:gap-10 lg:py-8 xl:grid xl:grid-cols-[1fr] px-4 md:px-8">
                    <Outlet />
                </main>
            </div >
        </div >
    );
}

function App() {
    return (
        <QueryClientProvider client={queryClient}>
            <AuthProvider>
                <Router>
                    <Routes>
                        <Route path="/" element={<Landing />} />
                        <Route path="/login" element={<Login />} />
                        <Route path="/app" element={<ProtectedRoute><MainLayout /></ProtectedRoute>}>
                            <Route index element={<Dashboard />} />
                            <Route path="upload/dataset" element={<UploadDataset />} />
                            <Route path="upload/jd" element={<UploadJD />} />
                            <Route path="candidates" element={<Candidates />} />
                            <Route path="candidates/:id" element={<CandidateDetails />} />
                            <Route path="compare" element={<Comparison />} />
                            <Route path="analytics" element={<Analytics />} />
                            <Route path="settings" element={<SettingsPage />} />
                        </Route>
                    </Routes>
                </Router>
            </AuthProvider>
        </QueryClientProvider>
    );
}

export default App;
