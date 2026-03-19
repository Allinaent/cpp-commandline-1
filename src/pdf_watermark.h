#ifndef PDF_WATERMARK_H
#define PDF_WATERMARK_H

#include <string>
#include <vector>

enum class Position {
    CENTER,
    TOP_LEFT,
    TOP_RIGHT,
    BOTTOM_LEFT,
    BOTTOM_RIGHT
};

struct WatermarkConfig {
    std::string inputPath;
    std::string outputPath;
    std::string text;
    Position position;
    float opacity;
    bool batchMode;
    
    WatermarkConfig() 
        : position(Position::CENTER)
        , opacity(0.5f)
        , batchMode(false)
    {}
};

class PdfWatermarker {
public:
    PdfWatermarker();
    ~PdfWatermarker();
    
    bool addWatermark(const WatermarkConfig& config);
    bool batchAddWatermark(const WatermarkConfig& config);
    Position stringToPosition(const std::string& posStr);
    
private:
    std::vector<std::string> getMatchingFiles(const std::string& pattern);
    std::string generateOutputPath(const std::string& inputPath);
    void calculatePosition(Position pos, float pageWidth, float pageHeight, 
                          float textWidth, float textHeight, float& x, float& y);
    bool createWatermarkPdf(const std::string& watermarkPath, 
                           const std::string& text, 
                           Position position,
                           float opacity);
    bool mergeWatermark(const std::string& inputPath,
                       const std::string& outputPath,
                       const std::string& watermarkPath);
};

#endif // PDF_WATERMARK_H
