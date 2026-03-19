cmake_minimum_required(VERSION 3.10)
project(pdf-watermark)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# 查找libharu库
find_library(HPDF_LIBRARY hpdf PATHS /usr/local/lib /usr/lib /opt/homebrew/lib)
find_path(HPDF_INCLUDE_DIR hpdf.h PATHS /usr/local/include /usr/include /opt/homebrew/include)

if(NOT HPDF_LIBRARY OR NOT HPDF_INCLUDE_DIR)
    message(FATAL_ERROR "libharu library not found. Please install it first.")
endif()

message(STATUS "Found libharu: ${HPDF_LIBRARY}")
message(STATUS "libharu include dir: ${HPDF_INCLUDE_DIR}")

# 查找ZLIB（libharu依赖）
find_package(ZLIB REQUIRED)

# 源文件
set(SOURCES
    src/main.cpp
    src/pdf_watermark.cpp
)

set(HEADERS
    src/pdf_watermark.h
)

# 创建可执行文件
add_executable(pdf-watermark ${SOURCES} ${HEADERS})

# 包含目录
target_include_directories(pdf-watermark PRIVATE ${HPDF_INCLUDE_DIR})

# 链接库
target_link_libraries(pdf-watermark 
    ${HPDF_LIBRARY}
    ZLIB::ZLIB
)

# 安装目标
install(TARGETS pdf-watermark DESTINATION bin)
