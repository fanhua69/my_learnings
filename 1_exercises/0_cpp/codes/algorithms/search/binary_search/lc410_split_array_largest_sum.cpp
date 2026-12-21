// uuid: 72babb4a-631f-4502-ab2c-1878fc922735

#include "headers.h"

namespace // === compiling unit namespace start
{

class Solution {
public:
    int splitArray(const std::vector<int>& nums, int m) {
        int64_t lo = *std::max_element(nums.begin(), nums.end());
        int64_t hi = std::accumulate(nums.begin(), nums.end(), int64_t{0});

        while (lo < hi) {
            int64_t mid = lo + (hi - lo) / 2;
            if (canSplit(nums, m, mid)) {
                hi = mid; // mid 可行，尝试更小的上限
            } else {
                lo = mid + 1; // mid 太小，必须增大上限
            }
        }
        return static_cast<int>(lo);
    }

private:
    static bool canSplit(const std::vector<int>& nums, int m, int64_t max_sum) {
        int segments = 1;
        int64_t cur_sum = 0;
        for (int x : nums) {
            if (cur_sum + x <= max_sum) {
                cur_sum += x;
            } else {
                ++segments;
                cur_sum = x;
                if (segments > m) {
                    return false;
                }
            }
        }
        return true;
    }

};

} // === compiling unit namespace end

void lc410_split_array_largest_sum_main()
{
}
