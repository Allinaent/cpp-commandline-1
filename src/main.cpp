#include "pdf_watermark.h"
#include <iostream>
#include <string>
#include <unistd.h>

void printUsage() {
    std::cout << "PDF Watermark Tool" << std::endl;
    std::cout << "Usage: pdf-watermark [OPTIONS]" << std::endl;
    std::cout << std::endl;
    std::cout << "Options:" << std::endl;
    std::cout << "  -i <input.pdf>    Input PDF file path (required)" << std::endl;
    std::cout << "  -o <output.pdf>   Output PDF file path (optional, default: add _watermarked suffix)" << std::endl;
    std::cout << "  -t <text>         Watermark text content (required)" << std::endl;
    std::cout << "  -p <position>     Watermark position (center/top-left/top-right/bottom-left/bottom-right)" << std::endl;
    std::cout << "                    Default: center" << std::endl;
    std::cout << "  -a <opacity>      Opacity (0.0 - 1.0, default: 0.5)" << std::endl;
    std::cout << "  -b                Batch mode (supports wildcards like ./*.pdf)" << std::endl;
    std::cout << "  -h                Show this help message" << std::endl;
    std::cout << std::endl;
    std::cout << "Examples:" << std::endl;
    std::cout << "  Single file (default center position):" << std::endl;
    std::cout << "    pdf-watermark -i document.pdf -t \"Confidential\"" << std::endl;
    std::cout << std::endl;
    std::cout << "  Specify position and opacity:" << std::endl;
    std::cout << "    pdf-watermark -i report.pdf -t \"Internal Use Only\" -p bottom-right -a 0.3" << std::endl;
    std::cout << std::endl;
    std::cout << "  Batch processing:" << std::endl;
    std::cout << "    pdf-watermark -b -i \"./*.pdf\" -t \"Draft\" -p top-left" << std::endl;
}

int main(int argc, char* argv[]) {
    int opt;
    WatermarkConfig config;
    
    while ((opt = getopt(argc, argv, "i:o:t:p:a:bh")) != -1) {
        switch (opt) {
            case 'i':
                config.inputPath = optarg;
                break;
            case 'o':
                config.outputPath = optarg;
                break;
            case 't':
                config.text = optarg;
                break;
            case 'p':
                config.position = PdfWatermarker().stringToPosition(optarg);
                break;
            case 'a':
                try {
                    config.opacity = std::stof(optarg);
                    if (config.opacity < 0.0f || config.opacity > 1.0f) {
                        std::cerr << "Error: Opacity must be between 0.0 and 1.0" << std::endl;
                        return 1;
                    }
                } catch (const std::exception& e) {
                    std::cerr << "Error: Invalid opacity value" << std::endl;
                    return 1;
                }
                break;
            case 'b':
                config.batchMode = true;
                break;
            case 'h':
                printUsage();
                return 0;
            default:
                printUsage();
                return 1;
        }
    }
    
    // 验证必需参数
    if (config.inputPath.empty()) {
        std::cerr << "Error: Input file (-i) is required" << std::endl;
        printUsage();
        return 1;
    }
    
    if (config.text.empty()) {
        std::cerr << "Error: Watermark text (-t) is required" << std::endl;
        printUsage();
        return 1;
    }
    
    // 执行水印添加
    PdfWatermarker watermarker;
    bool success;
    
    if (config.batchMode) {
        success = watermarker.batchAddWatermark(config);
    } else {
        success = watermarker.addWatermark(config);
    }
    
    return success ? 0 : 1;
}
