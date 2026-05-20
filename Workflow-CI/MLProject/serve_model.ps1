$run_id = (Get-ChildItem -Path mlruns\0 | Sort-Object CreationTime -Descending | Select-Object -First 1).Name
Write-Host "=========================================================="
Write-Host "MENJALANKAN MODEL SERVING MLFLOW..."
Write-Host "Command: mlflow models serve -m mlruns/0/$run_id/artifacts/model -p 1234"
Write-Host "=========================================================="
Write-Host "(SILAKAN AMBIL SCREENSHOT TERMINAL INI SEKARANG JUGA SEBAGAI BUKTI SERVING)"
mlflow models serve -m mlruns/0/$run_id/artifacts/model -p 1234
