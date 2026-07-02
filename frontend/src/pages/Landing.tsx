import { motion, Variants } from "framer-motion";
import { Link } from "react-router-dom";
import { ArrowRight, Brain, Zap, Layers, BarChart } from "lucide-react";

const fadeUp: Variants = {
    hidden: { opacity: 0, y: 30 },
    visible: { opacity: 1, y: 0, transition: { duration: 0.6, ease: "easeOut" } },
};

const stagger: Variants = {
    hidden: { opacity: 0 },
    visible: { opacity: 1, transition: { staggerChildren: 0.2 } },
};

export default function Landing() {
    return (
        <div className="min-h-screen bg-background text-foreground selection:bg-primary/30 flex flex-col overflow-x-hidden">
            {/* Background glow effects */}
            <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] rounded-full bg-primary/20 blur-[120px] pointer-events-none" />
            <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] rounded-full bg-blue-500/10 blur-[120px] pointer-events-none" />

            {/* Header */}
            <header className="py-6 px-8 flex justify-between items-center z-10">
                <div className="flex items-center space-x-2">
                    <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-primary to-blue-600 flex items-center justify-center shadow-lg shadow-primary/20">
                        <Brain className="w-5 h-5 text-white" />
                    </div>
                    <span className="font-bold text-xl tracking-tight">TalentLens</span>
                </div>
                <div className="flex items-center space-x-6">
                    <Link to="/app" className="text-sm font-medium text-muted-foreground hover:text-foreground transition-colors">
                        Product
                    </Link>
                    <Link to="/app" className="text-sm font-medium text-muted-foreground hover:text-foreground transition-colors">
                        Methodology
                    </Link>
                    <Link
                        to="/app"
                        className="text-sm font-medium bg-foreground text-background px-4 py-2 rounded-full hover:bg-foreground/90 transition-all shadow-md hover:shadow-lg translate-y-0 hover:-translate-y-0.5"
                    >
                        Launch Platform
                    </Link>
                </div>
            </header>

            {/* Hero Section */}
            <main className="flex-1 flex flex-col items-center justify-center px-6 relative z-10 mt-16 md:mt-24">
                <motion.div
                    initial="hidden"
                    animate="visible"
                    variants={stagger}
                    className="max-w-4xl mx-auto text-center"
                >
                    <motion.div variants={fadeUp} className="mb-6 flex justify-center">
                        <span className="inline-flex items-center space-x-2 px-3 py-1 rounded-full border border-primary/30 bg-primary/10 text-primary text-sm font-medium backdrop-blur-sm">
                            <span className="flex h-2 w-2 rounded-full bg-primary animate-pulse" />
                            <span>Engineered for intelligence.</span>
                        </span>
                    </motion.div>

                    <motion.h1
                        variants={fadeUp}
                        className="text-5xl md:text-7xl font-extrabold tracking-[-0.04em] leading-[1.1] mb-8"
                    >
                        Find the right talent with{" "}
                        <span className="text-transparent bg-clip-text bg-gradient-to-r from-primary via-blue-400 to-indigo-500">
                            precision AI.
                        </span>
                    </motion.h1>

                    <motion.p
                        variants={fadeUp}
                        className="text-lg md:text-xl text-muted-foreground mb-10 max-w-2xl mx-auto font-medium"
                    >
                        Score, rank, and evaluate engineers dynamically against your job descriptions using 10-dimensional semantic and behavioral analysis.
                    </motion.p>

                    <motion.div variants={fadeUp} className="flex flex-col sm:flex-row items-center justify-center space-y-4 sm:space-y-0 sm:space-x-4">
                        <Link
                            to="/app"
                            className="w-full sm:w-auto inline-flex items-center justify-center h-12 px-8 rounded-full bg-primary text-primary-foreground font-semibold hover:bg-primary/90 transition-all shadow-lg shadow-primary/25 hover:shadow-primary/40 translate-y-0 hover:-translate-y-0.5"
                        >
                            Start Ranking
                            <ArrowRight className="ml-2 w-4 h-4" />
                        </Link>
                        <a
                            href="#features"
                            className="w-full sm:w-auto inline-flex items-center justify-center h-12 px-8 rounded-full border border-border bg-background/50 backdrop-blur font-medium hover:bg-muted transition-colors"
                        >
                            Explore Tech
                        </a>
                    </motion.div>
                </motion.div>

                {/* Dashboard Preview / Mockup */}
                <motion.div
                    initial={{ opacity: 0, y: 60 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.8, delay: 0.4, ease: [0.16, 1, 0.3, 1] }}
                    className="mt-20 w-full max-w-5xl rounded-2xl border border-white/10 bg-white/[0.02] p-2 backdrop-blur-xl shadow-2xl relative overflow-hidden"
                >
                    <div className="absolute inset-0 bg-gradient-to-tr from-primary/10 via-transparent to-purple-500/10 pointer-events-none" />
                    <div className="rounded-xl overflow-hidden border border-border/50 bg-background/80 shadow-inner">
                        {/* Window controls mockup */}
                        <div className="flex items-center px-4 py-3 border-b border-border/50 bg-muted/20">
                            <div className="flex space-x-2">
                                <div className="w-3 h-3 rounded-full bg-red-400/80" />
                                <div className="w-3 h-3 rounded-full bg-amber-400/80" />
                                <div className="w-3 h-3 rounded-full bg-green-400/80" />
                            </div>
                            <div className="mx-auto flex items-center space-x-2 text-xs text-muted-foreground bg-muted/50 px-2 py-1 rounded">
                                <span>talentlens.ai</span>
                            </div>
                        </div>
                        {/* Content Mockup */}
                        <div className="p-6 grid grid-cols-1 md:grid-cols-3 gap-6">
                            <div className="col-span-2 space-y-4">
                                <div className="h-8 w-1/3 bg-muted rounded-md animate-pulse" />
                                <div className="h-32 w-full bg-muted/60 rounded-md animate-pulse" />
                                <div className="h-64 w-full bg-muted/40 rounded-md animate-pulse" />
                            </div>
                            <div className="space-y-4">
                                <div className="h-8 w-1/2 bg-muted rounded-md animate-pulse" />
                                <div className="h-24 w-full bg-muted/60 rounded-md animate-pulse" />
                                <div className="h-24 w-full bg-muted/60 rounded-md animate-pulse" />
                            </div>
                        </div>
                    </div>
                </motion.div>
            </main>

            {/* Features grid */}
            <section id="features" className="py-32 px-6 mt-10 border-t border-border/40 relative z-10 w-full max-w-6xl mx-auto">
                <div className="text-center mb-16">
                    <h2 className="text-3xl font-bold tracking-tight mb-4">Enterprise-grade capabilities</h2>
                    <p className="text-muted-foreground max-w-2xl mx-auto">Our 10-dimensional evaluation engine leaves no stone unturned.</p>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
                    {[
                        { icon: Zap, title: "Dynamic Weights", desc: "Instantly adjusts scoring importance based on the unique demands of your job descriptions." },
                        { icon: Layers, title: "Multi-Agent System", desc: "7 specialized AI agents concurrently analyze experience, technical fit, risk, and behavioral signals." },
                        { icon: BarChart, title: "Delta Analysis", desc: "Compare candidates side-by-side to understand exact strengths and weaknesses down to the point." },
                    ].map((feature, i) => (
                        <motion.div
                            initial={{ opacity: 0, y: 20 }}
                            whileInView={{ opacity: 1, y: 0 }}
                            viewport={{ once: true, margin: "-100px" }}
                            transition={{ delay: i * 0.1, duration: 0.5 }}
                            key={i}
                            className="p-6 rounded-2xl border border-border/50 bg-muted/10 hover:bg-muted/20 transition-colors shadow-sm"
                        >
                            <div className="w-12 h-12 rounded-lg bg-primary/10 flex items-center justify-center mb-4">
                                <feature.icon className="w-6 h-6 text-primary" />
                            </div>
                            <h3 className="text-lg font-semibold mb-2">{feature.title}</h3>
                            <p className="text-muted-foreground text-sm leading-relaxed">{feature.desc}</p>
                        </motion.div>
                    ))}
                </div>
            </section>

            <footer className="py-8 text-center text-sm text-muted-foreground border-t border-border/40 mt-auto">
                © 2026 TalentLens. All rights reserved.
            </footer>
        </div>
    );
}
