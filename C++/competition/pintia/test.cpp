#include <bits/stdc++.h>
using namespace std;

#define endl '\n'

typedef long long LL;
typedef unsigned long long ULL;

const ULL P = 1333331;
const int N = 1e4 + 10;

int fa[N];

int p(int x) {
    if (fa[x] != x) return fa[x] = p(fa[x]);
}

int main() {
    ios::sync_with_stdio(0);
    cin.tie(0);
    
    int n, m;
    cin >> n >> m;
    
    for (int i = 1; i <= m; i ++ ) {
        fa[i] = i;
    }

    for (int i = 0; i < n; i ++ ) {
        int k;
        cin >> k;
        int a, b;
        int minn = m + 1;
        vector<int> vec(k);
        for (int j = 0; j < k; j ++ ) {
            cin >> vec[j];
            minn = min(vec[j], minn);
        }
        a = p(minn);
        for (int j = 0; j < k; j ++ ) {
            b = p(vec[j]);
            fa[b] = a;
        }
    }

    vector<int> ans;
    for (int i = 1; i <= m; i ++ ) {
        if (i == p(i)) ans.push_back(i);
    }
    for (int i = 0; i < ans.size(); i ++ ) {
        cout << ans[i] << ' ';
    }
    cout << endl;

    return 0;

}