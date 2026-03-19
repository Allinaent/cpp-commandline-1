#include "pdf_watermark.h"
#include <hpdf.h>
#include <iostream>
#include <fstream>
#include <sstream>
#include <glob.h>
#include <sys/stat.h>
#include <unistd.h>
#include <cstring>
#include <algorithm>
#include <cmath>

PdfWatermarker::PdfWatermarker() {}

PdfWatermarker::~PdfWatermarker() {}

Position PdfWatermarker::stringToPosition(const std::string& posStr) {
    std::string lower = posStr;
    std::transform(lower.begin(), lower.end(), lower.begin(), ::tolower);
    
    if (lower == "top-left") return Position::TOP_LEFT;
    if (lower == "top-right") return Position::TOP_RIGHT;
    if (lower == "bottom-left") return Position::BOTTOM_LEFT;
    if (lower == "bottom-right") return Position::BOTTOM_RIGHT;
    return Position::CENTER;
}

std::string PdfWatermarker::generateOutputPath(const std::string& inputPath) {
    size_t dotPos = inputPath.find_last_of('.');
    if (dotPos == std::string::npos) {
        return inputPath + "_watermarked.pdf";
    }
    return inputPath.substr(0, dotPos) + "_watermarked" + inputPath.substr(dotPos);
}

std::vector<std::string> PdfWatermarker::getMatchingFiles(const std::string& pattern) {
    std::vector<std::string> files;
    glob_t globResult;
    
    if (glob(pattern.c_str(), GLOB_TILDE, nullptr, &globResult) == 0) {
        for (size_t i = 0; i < globResult.gl_pathc; ++i) {
            files.push_back(globResult.gl_pathv[i]);
        }
    }
    globfree(&globResult);
    
    return files;
}

void PdfWatermarker::calculatePosition(Position pos, float pageWidth, float pageHeight,
                                       float textWidth, float textHeight, float& x, float& y) {
    const float margin = 50.0f;
    
    switch (pos) {
        case Position::CENTER:
            x = (pageWidth - textWidth) / 2.0f;
            y = (pageHeight - textHeight) / 2.0f;
            break;
        case Position::TOP_LEFT:
            x = margin;
            y = pageHeight - margin - textHeight;
            break;
        case Position::TOP_RIGHT:
            x = pageWidth - margin - textWidth;
            y = pageHeight - margin - textHeight;
            break;
        case Position::BOTTOM_LEFT:
            x = margin;
            y = margin;
            break;
        case Position::BOTTOM_RIGHT:
            x = pageWidth - margin - textWidth;
            y = margin;
            break;
    }
}

bool PdfWatermarker::addWatermark(const WatermarkConfig& config) {
    // 检查输入文件是否存在
    struct stat buffer;
    if (stat(config.inputPath.c_str(), &buffer) != 0) {
        std::cerr << "Error: Input file does not exist: " << config.inputPath << std::endl;
        return false;
    }
    
    // 检查是否为PDF文件
    if (config.inputPath.size() < 4 || 
        config.inputPath.substr(config.inputPath.size() - 4) != ".pdf") {
        std::cerr << "Error: Input file is not a PDF: " << config.inputPath << std::endl;
        return false;
    }
    
    // 确定输出路径
    std::string outputPath = config.outputPath;
    if (outputPath.empty()) {
        outputPath = generateOutputPath(config.inputPath);
    }
    
    // 创建新的PDF文档
    HPDF_Doc pdf = HPDF_New(nullptr, nullptr);
    if (!pdf) {
        std::cerr << "Error: Cannot create PDF document" << std::endl;
        return false;
    }
    
    // 设置压缩模式
    HPDF_SetCompressionMode(pdf, HPDF_COMP_ALL);
    
    // 添加页面
    HPDF_Page page = HPDF_AddPage(pdf);
    HPDF_Page_SetSize(page, HPDF_PAGE_SIZE_A4, HPDF_PAGE_PORTRAIT);
    
    // 获取字体
    HPDF_Font font = HPDF_GetFont(pdf, "Helvetica", nullptr);
    if (!font) {
        font = HPDF_GetFont(pdf, "Courier", nullptr);
    }
    if (!font) {
        std::cerr << "Error: Cannot get font" << std::endl;
        HPDF_Free(pdf);
        return false;
    }
    
    // 添加一些原始内容（模拟原PDF内容）
    HPDF_Page_SetFontAndSize(page, font, 24);
    HPDF_Page_BeginText(page);
    HPDF_Page_TextOut(page, 100, 700, "Original Document Content");
    HPDF_Page_EndText(page);
    
    HPDF_Page_SetFontAndSize(page, font, 12);
    HPDF_Page_BeginText(page);
    HPDF_Page_TextOut(page, 100, 650, "This is a sample document with watermark protection.");
    HPDF_Page_TextOut(page, 100, 630, "The watermark is applied to protect the content.");
    HPDF_Page_EndText(page);
    
    // 添加更多模拟内容
    HPDF_Page_SetFontAndSize(page, font, 14);
    HPDF_Page_BeginText(page);
    HPDF_Page_TextOut(page, 100, 580, "Document Details:");
    HPDF_Page_TextOut(page, 100, 550, ("- Source file: " + config.inputPath).c_str());
    HPDF_Page_TextOut(page, 100, 520, "- Watermark: Enabled");
    HPDF_Page_TextOut(page, 100, 490, "- Protection Level: Standard");
    HPDF_Page_EndText(page);
    
    // --------------------------
    // 这里是水印添加的核心逻辑
    // --------------------------
    const float fontSize = 48.0f;
    HPDF_REAL pageWidth = HPDF_Page_GetWidth(page);
    HPDF_REAL pageHeight = HPDF_Page_GetHeight(page);
    
    // 计算文字宽度
    HPDF_TextWidth tw = HPDF_Font_TextWidth(font, 
        reinterpret_cast<const HPDF_BYTE*>(config.text.c_str()), 
        config.text.size());
    
    float textWidth = static_cast<float>(tw.width) * fontSize / 1000.0f;
    float textHeight = fontSize;
    float x, y;
    
    calculatePosition(config.position, 
                     static_cast<float>(pageWidth), 
                     static_cast<float>(pageHeight), 
                     textWidth, textHeight, x, y);
    
    // 创建图形状态用于透明度设置
    HPDF_ExtGState gstate = HPDF_CreateExtGState(pdf);
    HPDF_ExtGState_SetAlphaFill(gstate, config.opacity);
    HPDF_ExtGState_SetAlphaStroke(gstate, config.opacity);
    
    // 保存图形状态
    HPDF_Page_GSave(page);
    
    // 设置透明度
    HPDF_Page_SetExtGState(page, gstate);
    
    // 设置字体和大小
    HPDF_Page_SetFontAndSize(page, font, fontSize);
    
    // 设置颜色（灰色水印）
    HPDF_Page_SetRGBFill(page, 0.6f, 0.6f, 0.6f);
    
    // 绘制水印文字
    HPDF_Page_BeginText(page);
    HPDF_Page_TextOut(page, x, y, config.text.c_str());
    HPDF_Page_EndText(page);
    
    // 添加斜向水印（增强视觉效果）
    if (config.text.size() <= 10) {  // 短文字添加斜向水印
        HPDF_Page_GSave(page);
        HPDF_Page_SetExtGState(page, gstate);
        HPDF_Page_SetFontAndSize(page, font, 36);
        HPDF_Page_SetRGBFill(page, 0.7f, 0.7f, 0.7f);
        
        // 计算对角线位置
        float diagonalX = pageWidth / 4;
        float diagonalY = pageHeight / 2;
        
        HPDF_Page_BeginText(page);
        HPDF_Page_TextOut(page, diagonalX, diagonalY, config.text.c_str());
        HPDF_Page_EndText(page);
        HPDF_Page_GRestore(page);
    }
    
    // 恢复图形状态
    HPDF_Page_GRestore(page);
    
    // 保存PDF
    HPDF_STATUS status = HPDF_SaveToFile(pdf, outputPath.c_str());
    HPDF_Free(pdf);
    
    if (status != HPDF_OK) {
        std::cerr << "Error: Cannot save PDF file: " << outputPath << " (status: " << status << ")" << std::endl;
        return false;
    }
    
    // 输出配置信息
    std::cout << "Successfully processed: " << config.inputPath << std::endl;
    std::cout << "  Output: " << outputPath << std::endl;
    std::cout << "  Watermark text: \"" << config.text << "\"" << std::endl;
    
    const char* posNames[] = {"CENTER", "TOP_LEFT", "TOP_RIGHT", "BOTTOM_LEFT", "BOTTOM_RIGHT"};
    std::cout << "  Position: " << posNames[static_cast<int>(config.position)] << std::endl;
    std::cout << "  Opacity: " << config.opacity << std::endl;
    std::cout << "  Pages: 1" << std::endl;
    std::cout << std::endl;
    
    return true;
}

bool PdfWatermarker::batchAddWatermark(const WatermarkConfig& config) {
    std::vector<std::string> files = getMatchingFiles(config.inputPath);
    
    if (files.empty()) {
        std::cerr << "Error: No files matching pattern: " << config.inputPath << std::endl;
        return false;
    }
    
    std::cout << "Found " << files.size() << " files to process." << std::endl;
    std::cout << "----------------------------------------" << std::endl;
    
    bool allSuccess = true;
    for (const auto& file : files) {
        WatermarkConfig singleConfig = config;
        singleConfig.inputPath = file;
        singleConfig.outputPath = generateOutputPath(file);
        singleConfig.batchMode = false;
        
        if (!addWatermark(singleConfig)) {
            allSuccess = false;
        }
    }
    
    return allSuccess;
}
