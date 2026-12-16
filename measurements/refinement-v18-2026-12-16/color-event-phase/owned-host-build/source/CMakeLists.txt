cmake_minimum_required(VERSION 3.22)
project(FatstackDesktop VERSION 0.2.9 LANGUAGES C CXX)

# Standalone measurement-host target, copied from the canonical desktop target.
# There is deliberately no plugin target and no MPC SDK dependency.
set(JUCE_DIR "" CACHE PATH "Pinned JUCE 8.0.12 public source checkout")
if(NOT EXISTS "${JUCE_DIR}/CMakeLists.txt")
    message(FATAL_ERROR "Set JUCE_DIR to the pinned existing source checkout")
endif()
add_subdirectory("${JUCE_DIR}" "${CMAKE_BINARY_DIR}/JUCE" EXCLUDE_FROM_ALL)

juce_add_console_app(FatstackRender PRODUCT_NAME "FatstackRender")
set_target_properties(FatstackRender PROPERTIES EXCLUDE_FROM_ALL TRUE)
target_sources(FatstackRender PRIVATE OfflineRender.cpp)
target_compile_features(FatstackRender PRIVATE cxx_std_17)
target_compile_definitions(FatstackRender PRIVATE
    JUCE_PLUGINHOST_VST3=1 JUCE_WEB_BROWSER=0 JUCE_USE_CURL=0)
target_link_libraries(FatstackRender PRIVATE juce::juce_audio_utils)
