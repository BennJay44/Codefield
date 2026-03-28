// teamname:猫尾草
#include <iostream>
#include <vector>

#define endl '\n'

using namespace std;

typedef long long LL;

// rem <= 60 时可精确用 2^(rem-v) 统计每个分支块大小。
// rem > 60 时，第一个分支大小已超过 1e18，k 一定落在第一个分支。
static int pick_value(int rem, unsigned long long k, unsigned long long &before) {
    before = 0;
    if (rem > 60) {
        return 1;
    }

    unsigned long long sum = 0;
    for (int v = 1; v <= rem; ++v) {
        unsigned long long block = 1ULL << (rem - v);
        unsigned long long old_sum = sum;
        sum += block;
        if (sum >= k) {
            before = old_sum;
            return v;
        }
    }
    return rem;
}

void solve() {
    int x;
    unsigned long long k;
    cin >> x >> k;

    vector<int> ans;
    int rem = x;

    while (true) {
        unsigned long long before = 0;
        int v = pick_value(rem, k, before);
        ans.push_back(v);
        rem -= v;
        k -= before;

        if (k == 1) {
            break;
        }

        // 当前序列本身在其子树中排第一，跳过它后进入子序列选择。
        --k;
    }

    for (int i = 0; i < (int)ans.size(); ++i) {
        if (i) cout << ' ';
        cout << ans[i];
    }
    cout << endl;

}
    

int main() {
    ios::sync_with_stdio(false);
    cin.tie(0);

    int T = 1;
    cin >> T;

    while (T--) {
        solve();
    }

    return 0;
}