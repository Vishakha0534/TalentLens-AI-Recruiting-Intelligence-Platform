import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { apiClient } from '@/api/client';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { UploadCloud, CheckCircle2, Loader2, FileJson } from 'lucide-react';

export default function UploadDataset() {
    const [file, setFile] = useState<File | null>(null);
    const [dragActive, setDragActive] = useState(false);

    const mutation = useMutation({
        mutationFn: async (formData: FormData) => {
            const res = await apiClient.post('/datasets/upload', formData, {
                headers: {
                    'Content-Type': 'multipart/form-data',
                },
            });
            return res.data;
        },
    });

    const handleDrag = (e: React.DragEvent) => {
        e.preventDefault();
        e.stopPropagation();
        if (e.type === "dragenter" || e.type === "dragover") {
            setDragActive(true);
        } else if (e.type === "dragleave") {
            setDragActive(false);
        }
    };

    const handleDrop = (e: React.DragEvent) => {
        e.preventDefault();
        e.stopPropagation();
        setDragActive(false);
        if (e.dataTransfer.files && e.dataTransfer.files[0]) {
            setFile(e.dataTransfer.files[0]);
        }
    };

    const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        e.preventDefault();
        if (e.target.files && e.target.files[0]) {
            setFile(e.target.files[0]);
        }
    };

    const handleUpload = () => {
        if (!file) return;
        const formData = new FormData();
        formData.append("file", file);
        mutation.mutate(formData);
    };

    return (
        <div className="max-w-3xl mx-auto space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
            <div>
                <h1 className="text-3xl font-bold tracking-tight">Upload Dataset</h1>
                <p className="text-muted-foreground mt-2">Ingest synthetic or real candidate JSON data into the TalentLens engine.</p>
            </div>

            <Card className="border-border/50 bg-card/50 backdrop-blur">
                <CardHeader>
                    <CardTitle>Data Source</CardTitle>
                    <CardDescription>Drag and drop a JSON file containing candidate arrays.</CardDescription>
                </CardHeader>
                <CardContent>
                    <div
                        className={`relative flex flex-col items-center justify-center p-12 border-2 border-dashed rounded-xl transition-all ${dragActive ? 'border-primary bg-primary/5' : 'border-border/60 hover:bg-muted/30'}`}
                        onDragEnter={handleDrag}
                        onDragLeave={handleDrag}
                        onDragOver={handleDrag}
                        onDrop={handleDrop}
                    >
                        <input
                            type="file"
                            accept=".json"
                            className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                            onChange={handleChange}
                        />
                        {file ? (
                            <div className="flex flex-col items-center space-y-2 text-center pointer-events-none">
                                <div className="w-12 h-12 rounded-full bg-primary/10 flex items-center justify-center">
                                    <FileJson className="w-6 h-6 text-primary" />
                                </div>
                                <p className="text-sm font-medium">{file.name}</p>
                                <p className="text-xs text-muted-foreground">{(file.size / 1024 / 1024).toFixed(3)} MB</p>
                            </div>
                        ) : (
                            <div className="flex flex-col items-center space-y-2 text-center pointer-events-none">
                                <div className="w-12 h-12 rounded-full bg-muted flex items-center justify-center">
                                    <UploadCloud className="w-6 h-6 text-muted-foreground" />
                                </div>
                                <p className="text-sm font-medium">Click or drag file to this area to upload</p>
                                <p className="text-xs text-muted-foreground">Supports .json file up to 50MB</p>
                            </div>
                        )}
                    </div>

                    <div className="mt-6 flex justify-end">
                        <Button
                            onClick={handleUpload}
                            disabled={!file || mutation.isPending}
                            className="w-full sm:w-auto shadow-md"
                        >
                            {mutation.isPending ? (
                                <>
                                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                                    Uploading...
                                </>
                            ) : mutation.isSuccess ? (
                                <>
                                    <CheckCircle2 className="mr-2 h-4 w-4 text-emerald-400" />
                                    Success
                                </>
                            ) : (
                                'Upload Candidates'
                            )}
                        </Button>
                    </div>

                    {mutation.isSuccess && mutation.data && (
                        <div className="mt-6 p-4 bg-emerald-500/10 border border-emerald-500/20 rounded-lg text-sm text-emerald-600 dark:text-emerald-400">
                            <span className="font-semibold">{mutation.data.inserted_count} candidates</span> successfully ingested.
                            {mutation.data.skipped_count > 0 && ` (${mutation.data.skipped_count} skipped)`}
                        </div>
                    )}

                    {mutation.isError && (
                        <div className="mt-6 p-4 bg-destructive/10 border border-destructive/20 rounded-lg text-sm text-destructive font-medium">
                            Error uploading file. Check console for details.
                        </div>
                    )}
                </CardContent>
            </Card>
        </div>
    );
}
