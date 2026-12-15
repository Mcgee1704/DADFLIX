// DADFLIX. Stream of downscaled luma frames in, robust image velocities out.
// The process sees neither original paths nor any writable output files.
#include <opencv2/video/tracking.hpp>
#include <opencv2/features.hpp>
#include <opencv2/imgproc.hpp>
#include <algorithm>
#include <array>
#include <cmath>
#include <iostream>
#include <vector>

using Point = cv::Point2f;
static float median(std::vector<float> &v) {
    auto m = v.begin()+v.size()/2;
    std::nth_element(v.begin(),m,v.end());
    return *m;
}

static void pairMotion(const cv::Mat& a,const cv::Mat& b) {
    const int w=a.cols,h=a.rows;
    std::vector<Point> corners,from,to;
    cv::goodFeaturesToTrack(a,corners,150,.012,5);
    // Limit the influence of a moving face or a title in one part of the frame.
    std::array<int,24> cells{};
    std::vector<int> index;
    for (Point p:corners) {
        if(p.x<5 || p.y<5 || p.x>=w-5 || p.y>=h-5) continue;
        int cell=int(p.x*6/w)+6*int(p.y*4/h);
        if(cells[cell]++>=3) continue;
        from.push_back(p); index.push_back(cell);
    }
    const auto reject=[](){std::cout << "0 0 0\n";};
    if(from.size()<9) return reject();
    std::vector<unsigned char> valid;
    std::vector<float> error;
    cv::calcOpticalFlowPyrLK(a,b,from,to,valid,error,cv::Size(13,13),2,
        cv::TermCriteria(cv::TermCriteria::COUNT|cv::TermCriteria::EPS,10,.025));
    std::vector<float> xs,ys;
    for(size_t i=0;i<from.size();++i) {
        Point d=to[i]-from[i];
        if(!valid[i] || error[i]>17 || std::abs(d.x)>w*.12 || std::abs(d.y)>h*.12 ||
           to[i].x<3 || to[i].y<3 || to[i].x>=w-3 || to[i].y>=h-3) {
            valid[i]=0;continue;
        }
        xs.push_back(d.x);ys.push_back(d.y);
    }
    if(xs.size()<8 || xs.size()<from.size()*.44) return reject();
    const Point mid(median(xs),median(ys));
    // Consensus around median flow. Require support spanning the image and
    // check the shifted brightness residual separately to reject scene changes.
    float radius=.95f+.06f*cv::norm(mid);
    int count=0,zones=0;
    cells.fill(0);
    Point sum(0,0),min(w,h),max(0,0);
    for(size_t i=0;i<from.size();++i) {
        if(!valid[i]) continue;
        Point d=to[i]-from[i],p=from[i];
        if(cv::norm(d-mid)>radius) continue;
        if(!cells[index[i]]++) ++zones;
        min.x=std::min(min.x,p.x); min.y=std::min(min.y,p.y);
        max.x=std::max(max.x,p.x); max.y=std::max(max.y,p.y);
        sum+=d; ++count;
    }
    if(count<7 || zones<5 || count<from.size()*.39 || count<xs.size()*.56 ||
        max.x-min.x<.34*w || max.y-min.y<.28*h) return reject();
    const Point flow=sum*(1.f/count);
    const int dx=std::lround(flow.x),dy=std::lround(flow.y);
    cv::Rect overlap(std::max(0,-dx),std::max(0,-dy),w-std::abs(dx),h-std::abs(dy));
    double diff=cv::norm(a(overlap),b(overlap+cv::Point(dx,dy)),cv::NORM_L1)/overlap.area();
    if(diff>23) return reject();
    std::cout << flow.x/w << ' ' << flow.y/h << ' ' << double(count)/from.size() << '\n';
}
int main(int argc,char** argv) {
    if(argc!=3) return 2;
    const int w=std::stoi(argv[1]),h=std::stoi(argv[2]);
    if(w<64 || h<64 || w>384 || h>384) return 2;
    cv::setNumThreads(1);
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    cv::Mat a(h,w,CV_8UC1),b(h,w,CV_8UC1);
    bool first=true;
    while(std::cin.read(reinterpret_cast<char*>(b.data),w*h)) {
        if(first) std::cout << "0 0 0\n";
        else pairMotion(a,b);
        first=false;
        std::swap(a,b);
    }
    return first || std::cin.gcount()!=0 ? 1:0;
}
