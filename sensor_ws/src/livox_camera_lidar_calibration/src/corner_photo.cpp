#include <ros/ros.h>
#include <image_transport/image_transport.h>
#include <opencv2/highgui/highgui.hpp>
#include <cv_bridge/cv_bridge.h>
#include <stdio.h>
#include <opencv2/imgproc/imgproc.hpp>
#include <iostream>
#include <fstream>
#include <opencv2/opencv.hpp>
#include <string>

#include "common.h"

using namespace std;

void writeData(const string filename, const float x, const float y, uint mode);

cv::Mat gray_img, src_img;
cv::RNG  random_number_generator;
string photo_path, output_name, intrinsic_path;

// 🌟 升级：添加全局变量存储鼠标点击的角点
vector<cv::Point2f> corners;

// 🌟 升级：鼠标点击事件回调函数
void onMouse(int event, int x, int y, int flags, void* userdata) {
    if (event == cv::EVENT_LBUTTONDOWN) {
        if (corners.size() < 4) {
            corners.push_back(cv::Point2f(x, y));
            cout << "=> 成功获取第 " << corners.size() << " 个角点坐标 : (" << x << ", " << y << ")" << endl;
            // 在图上画个红点反馈一下
            cv::Mat* img = (cv::Mat*)userdata;
            cv::circle(*img, cv::Point(x, y), 4, cv::Scalar(0, 0, 255), -1);
            cv::imshow("source", *img);
        }
    }
}

void writeData(const string filename, const float x, const float y, uint mode) {
    ofstream outfile(filename.c_str(), ios_base::app);
    if (!outfile) {
        cout << "Can not open the file: " << filename << endl;
        exit(0);
    }
    switch(mode) {
        case(0):
            outfile << "photo" << endl;
            outfile << "1" << endl;
            break;
        case(1):
            outfile << "2" << endl;
            break;
        case(2):
            outfile << "3" << endl;
            break;
        case(3):
            outfile << "4" << endl;
            break;
        default:
            cout << "[writeData] - Code error, unknown mode" << endl;
            exit(0);
    }
    outfile << float2str(x) << "        " << float2str(y) << endl;
}

void getParameters() {
    cout << "Get the parameters from the launch file" << endl;
    if (!ros::param::get("input_photo_path", photo_path)) {
        cout << "Can not get the value of input_photo_path" << endl;
        exit(1);
    }
    if (!ros::param::get("ouput_path", output_name)) {
        cout << "Can not get the value of ouput_path" << endl;
        exit(1);
    }
    if (!ros::param::get("intrinsic_path", intrinsic_path)) {
        cout << "Can not get the value of intrinsic_path" << endl;
        exit(1);
    }
}

int main(int argc, char **argv) {
    ros::init(argc, argv, "cornerPhoto");
    getParameters();

    src_img = cv::imread(photo_path);

    if(src_img.empty()) {  
        cout << "🤬 惊天大Bug：根本没读到图片！请检查路径：" << photo_path << endl;
        return 0;
    }

    // 🌟 升级：因为使用的是 image_rect，直接跳过冗余的 cv::remap 畸变矫正步骤，防止黑屏！
    
    cout << "=========================================" << endl;
    cout << " 请用鼠标依次点击标定板的四个最外围角点" << endl;
    cout << " 顺序：左上 -> 右上 -> 左下 -> 右下" << endl;
    cout << " 点击满 4 个点后，按键盘任意键进入下一步" << endl;
    cout << "=========================================" << endl;

    cv::namedWindow("source");
    // 🌟 升级：绑定鼠标回调函数
    cv::setMouseCallback("source", onMouse, &src_img);
    cv::imshow("source", src_img);
    
    // 等待用户点满4个点并按下任意键
    while (corners.size() < 4) {
        if (cv::waitKey(30) >= 0) {
            break; 
        }
    }
    
    // 🌟 升级：使用安全的销毁函数，防止误点 X 导致崩溃
    cv::destroyAllWindows();

    if (corners.size() < 4) {
        cout << "未点满4个角点，进程终止！" << endl;
        return 0;
    }

    cv::Size winSize = cv::Size(5, 5);
    cv::Size zerozone = cv::Size(-1, -1);
    cv::TermCriteria criteria = cv::TermCriteria(cv::TermCriteria::EPS + cv::TermCriteria::MAX_ITER, 40, 0.001);
    
    cv::cvtColor(src_img, gray_img, cv::COLOR_BGR2GRAY);
    // 亚像素级角点精调
    cv::cornerSubPix(gray_img, corners, winSize, zerozone, criteria);

    cv::Mat result_img = src_img.clone();
    for(uint t = 0; t < corners.size(); ++t) {
        cv::circle(result_img, corners[t], 3, cv::Scalar(random_number_generator.uniform(0, 255), random_number_generator.uniform(0, 255), random_number_generator.uniform(0, 255)), 1, 8, 0);
        printf("精调后坐标: (%.3f %.3f)\n", corners[t].x, corners[t].y);
        writeData(output_name, corners[t].x, corners[t].y, t);
    }
    
    cout << endl << "✅ 结果已保存！请按键盘任意键退出该图片..." << endl;
    cv::namedWindow("output");
    imshow("output", result_img);
    cv::waitKey(0);
    
    return 0;
}
