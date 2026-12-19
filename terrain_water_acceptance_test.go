package product_test

import (
    "errors"
    "product"
    "testing"
)

func sameGrid(a, b [][]int) bool {
    if len(a) != len(b) {
        return false
    }
    for i := range a {
        if len(a[i]) != len(b[i]) {
            return false
        }
        for j := range a[i] {
            if a[i][j] != b[i][j] {
                return false
            }
        }
    }
    return true
}

func sameInts(a, b []int) bool {
    if len(a) != len(b) {
        return false
    }
    for i := range a {
        if a[i] != b[i] {
            return false
        }
    }
    return true
}

func isDesc(s []int) bool {
    for i := 1; i < len(s); i++ {
        if s[i] > s[i-1] {
            return false
        }
    }
    return true
}

func copyGrid(h [][]int) [][]int {
    out := make([][]int, len(h))
    for i := range h {
        out[i] = append([]int(nil), h[i]...)
    }
    return out
}

func fillGrid(n, m, v int) [][]int {
    g := make([][]int, n)
    for i := range g {
        g[i] = make([]int, m)
        for j := range g[i] {
            g[i][j] = v
        }
    }
    return g
}

func TestGroup(t *testing.T) {
    t.Run("boş harita, boş satır ve farklı uzunluklu satırlar TrappedWater için ErrMap ve 0 döndürür", func(t *testing.T) {
        cases := [][][]int{nil, {}, {{}}, {{1}, {}}, {{1, 2}, {3}}}
        for i, h := range cases {
            v, err := product.TrappedWater(h)
            if !errors.Is(err, product.ErrMap) {
                t.Errorf("case %d: err=%v, want ErrMap", i, err)
            }
            if v != 0 {
                t.Errorf("case %d: value=%d, want 0", i, v)
            }
        }
    })

    t.Run("geçersiz harita için WaterLevels ve Basins da ErrMap döndürür ve sonuç nil olur", func(t *testing.T) {
        cases := [][][]int{nil, {}, {{}}, {{1}, {}}, {{1, 2}, {3}}}
        for i, h := range cases {
            g, err := product.WaterLevels(h)
            if !errors.Is(err, product.ErrMap) || g != nil {
                t.Errorf("WaterLevels case %d: grid=%v err=%v, want nil and ErrMap", i, g, err)
            }
            b, err := product.Basins(h)
            if !errors.Is(err, product.ErrMap) || b != nil {
                t.Errorf("Basins case %d: sizes=%v err=%v, want nil and ErrMap", i, b, err)
            }
        }
    })

    t.Run("tek hücreli [[5]] haritada su 0, seviye 5, tek havza [1] döner", func(t *testing.T) {
        v, err := product.TrappedWater([][]int{{5}})
        if err != nil || v != 0 {
            t.Fatalf("TrappedWater = %d, %v; want 0, nil", v, err)
        }
        g, err := product.WaterLevels([][]int{{5}})
        if err != nil || !sameGrid(g, [][]int{{5}}) {
            t.Fatalf("WaterLevels = %v, %v; want [[5]], nil", g, err)
        }
        b, err := product.Basins([][]int{{5}})
        if err != nil || !sameInts(b, []int{1}) {
            t.Fatalf("Basins = %v, %v; want [1], nil", b, err)
        }
    })

    t.Run("örnek 3x3 haritada TrappedWater 3 döner", func(t *testing.T) {
        v, err := product.TrappedWater([][]int{{3, 3, 3}, {3, 0, 3}, {3, 3, 2}})
        if err != nil || v != 3 {
            t.Errorf("TrappedWater = %d, %v; want 3, nil", v, err)
        }
    })

    t.Run("satırları {1,2,1} olan tek satırlık haritada tutulan su 0 olur", func(t *testing.T) {
        v, err := product.TrappedWater([][]int{{1, 2, 1}})
        if err != nil || v != 0 {
            t.Errorf("TrappedWater = %d, %v; want 0, nil", v, err)
        }
    })

    t.Run("negatif yükseklikler normal işlenir: [[-1,-1,-1],[-1,-5,-1],[-1,-1,-1]] için su 4 olur", func(t *testing.T) {
        v, err := product.TrappedWater([][]int{{-1, -1, -1}, {-1, -5, -1}, {-1, -1, -1}})
        if err != nil || v != 4 {
            t.Errorf("TrappedWater = %d, %v; want 4, nil", v, err)
        }
    })

    t.Run("komşuluk dörtyönlüdür: [[1,3,1],[3,0,3],[1,3,1]] için çapraz komşular sayılmaz ve su 3 olur", func(t *testing.T) {
        v, err := product.TrappedWater([][]int{{1, 3, 1}, {3, 0, 3}, {1, 3, 1}})
        if err != nil || v != 3 {
            t.Errorf("TrappedWater = %d, %v; want 3, nil", v, err)
        }
    })

    t.Run("500x500 harita, kenarı 9 ve merkezi 0 olan: tutulan su 9 olur", func(t *testing.T) {
        h := fillGrid(500, 500, 9)
        h[250][250] = 0
        v, err := product.TrappedWater(h)
        if err != nil || v != 9 {
            t.Errorf("TrappedWater = %d, %v; want 9, nil", v, err)
        }
    })

    t.Run("örnek 3x3 haritada seviyeler kenar yükseklikleri ve merkezde 3 olur: [[3,3,3],[3,3,3],[3,3,2]]", func(t *testing.T) {
        g, err := product.WaterLevels([][]int{{3, 3, 3}, {3, 0, 3}, {3, 3, 2}})
        want := [][]int{{3, 3, 3}, {3, 3, 3}, {3, 3, 2}}
        if err != nil || !sameGrid(g, want) {
            t.Errorf("WaterLevels = %v, %v; want %v, nil", g, err, want)
        }
    })

    t.Run("iç hücre alçak iç geçit üzerinden kenardaki 2 çıkışına bağlanır: seviye grid [[9,9,2,9,9],[9,3,2,7,9],[9,9,9,9,9]] olur", func(t *testing.T) {
        h := [][]int{{9, 9, 2, 9, 9}, {9, 3, 1, 7, 9}, {9, 9, 9, 9, 9}}
        want := [][]int{{9, 9, 2, 9, 9}, {9, 3, 2, 7, 9}, {9, 9, 9, 9, 9}}
        g, err := product.WaterLevels(h)
        if err != nil || !sameGrid(g, want) {
            t.Errorf("WaterLevels = %v, %v; want %v, nil", g, err, want)
        }
    })

    t.Run("[[9,9,2,9,9],[9,3,1,7,9],[9,9,9,9,9]] haritada tutulan su 1 olur", func(t *testing.T) {
        v, err := product.TrappedWater([][]int{{9, 9, 2, 9, 9}, {9, 3, 1, 7, 9}, {9, 9, 9, 9, 9}})
        if err != nil || v != 1 {
            t.Errorf("TrappedWater = %d, %v; want 1, nil", v, err)
        }
    })

    t.Run("kenar hücrelerin seviyesi kendi yüksekliğidir ve 3x4 sonuç girdiyle aynı boyuttadır: [[1,2,3,4],[5,2,9,6],[7,8,9,0]]", func(t *testing.T) {
        h := [][]int{{1, 2, 3, 4}, {5, 0, 9, 6}, {7, 8, 9, 0}}
        want := [][]int{{1, 2, 3, 4}, {5, 2, 9, 6}, {7, 8, 9, 0}}
        g, err := product.WaterLevels(h)
        if err != nil || !sameGrid(g, want) {
            t.Errorf("WaterLevels = %v, %v; want %v, nil", g, err, want)
        }
    })

    t.Run("üç fonksiyon da girdi ızgarasını değiştirmez", func(t *testing.T) {
        h := [][]int{{9, 9, 2, 9, 9}, {9, 3, 1, 7, 9}, {9, 9, 9, 9, 9}}
        orig := copyGrid(h)
        product.TrappedWater(h)
        product.WaterLevels(h)
        product.Basins(h)
        if !sameGrid(h, orig) {
            t.Errorf("input changed: %v, want %v", h, orig)
        }
    })

    t.Run("[[1,2,1]] için Basins [2,1] döner, orta hücrenin suyu sola gider", func(t *testing.T) {
        b, err := product.Basins([][]int{{1, 2, 1}})
        if err != nil || !sameInts(b, []int{2, 1}) {
            t.Errorf("Basins = %v, %v; want [2 1], nil", b, err)
        }
    })

    t.Run("örnek 3x3 haritada havza büyüklükleri [5,1,1,1,1] olur", func(t *testing.T) {
        b, err := product.Basins([][]int{{3, 3, 3}, {3, 0, 3}, {3, 3, 2}})
        if err != nil || !sameInts(b, []int{5, 1, 1, 1, 1}) {
            t.Errorf("Basins = %v, %v; want [5 1 1 1 1], nil", b, err)
        }
    })

    t.Run("eşit en alçak komşuda öncelik yukarı, sol, sağ, aşağı: [[9,1,9],[1,5,1],[9,1,9]] için havzalar [4,2,2,1] olur", func(t *testing.T) {
        b, err := product.Basins([][]int{{9, 1, 9}, {1, 5, 1}, {9, 1, 9}})
        if err != nil || !sameInts(b, []int{4, 2, 2, 1}) {
            t.Errorf("Basins = %v, %v; want [4 2 2 1], nil", b, err)
        }
    })

    t.Run("düz arazide her hücre ayrı bir çukurdur: [[2,2],[2,2]] için Basins [1,1,1,1] döner", func(t *testing.T) {
        b, err := product.Basins([][]int{{2, 2}, {2, 2}})
        if err != nil || !sameInts(b, []int{1, 1, 1, 1}) {
            t.Errorf("Basins = %v, %v; want [1 1 1 1], nil", b, err)
        }
    })

    t.Run("negatif yüksekliklerle [[-1,-3,-1]] için Basins [3] döner", func(t *testing.T) {
        b, err := product.Basins([][]int{{-1, -3, -1}})
        if err != nil || !sameInts(b, []int{3}) {
            t.Errorf("Basins = %v, %v; want [3], nil", b, err)
        }
    })

    t.Run("4x5 örüntü haritada havza büyüklükleri toplamı hücre sayısı 20 eder ve azalan sıralıdır", func(t *testing.T) {
        h := make([][]int, 4)
        for r := range h {
            h[r] = make([]int, 5)
            for c := range h[r] {
                h[r][c] = (r*7 + c*13) % 5
            }
        }
        b, err := product.Basins(h)
        if err != nil {
            t.Fatalf("Basins error: %v", err)
        }
        sum := 0
        for _, s := range b {
            sum += s
        }
        if sum != 20 || !isDesc(b) {
            t.Errorf("Basins = %v; want sum 20 and descending order", b)
        }
    })

    t.Run("500x500 örüntü haritada havza büyüklükleri toplamı 250000 eder ve azalan sıralıdır", func(t *testing.T) {
        h := make([][]int, 500)
        for r := range h {
            h[r] = make([]int, 500)
            for c := range h[r] {
                h[r][c] = (r*31 + c*17) % 11
            }
        }
        b, err := product.Basins(h)
        if err != nil {
            t.Fatalf("Basins error: %v", err)
        }
        sum := 0
        for _, s := range b {
            sum += s
        }
        if sum != 250000 || !isDesc(b) {
            t.Errorf("sum=%d, descending=%v; want sum 250000 and descending order", sum, isDesc(b))
        }
    })
}
