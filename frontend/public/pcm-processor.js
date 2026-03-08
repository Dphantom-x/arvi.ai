class PCMProcessor extends AudioWorkletProcessor {
    constructor() {
        super();
        // 1600 samples at 16kHz = 100ms chunks
        this.bufferSize = 1600;
        // Pre-allocate to avoid GC pauses during active processing
        this.buffer = new Int16Array(this.bufferSize);
        this.framesRecorded = 0;
    }

    process(inputs, outputs, parameters) {
        const input = inputs[0];

        if (!input || input.length === 0) return true;

        const channelData = input[0];

        for (let i = 0; i < channelData.length; i++) {
            // Hard-clip to [-1.0, 1.0] to prevent integer overflow during quantization
            const sample = Math.max(-1, Math.min(1, channelData[i]));

            // Quantize float32 to int16: negative scales against 0x8000, positive against 0x7FFF
            this.buffer[this.framesRecorded] = sample < 0 ? sample * 0x8000 : sample * 0x7FFF;
            this.framesRecorded++;

            if (this.framesRecorded === this.bufferSize) {
                // Slice the underlying ArrayBuffer for thread-safe transfer
                const bufferPayload = this.buffer.buffer.slice(0);
                this.port.postMessage(bufferPayload, [bufferPayload]);
                this.framesRecorded = 0;
            }
        }

        return true;
    }
}

registerProcessor('pcm-processor', PCMProcessor);
