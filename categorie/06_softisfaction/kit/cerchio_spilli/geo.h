/* misure in comune tra fisica e resa */
#define CX 540.f
#define CY 1075.f
#define RR 432.f          /* mezzeria del telaio */
#define RI 408.f          /* dove rimbalzano le bolle */
#define NN 5
#define NHW 8.f           /* mezzo spessore dell'ago */
#define NL_ 905.f         /* lunghezza dell'ago */
static const float FI[NN]={.47f,2.62f,-.36f,3.60f,-1.72f};   /* direzione di ogni ago */
static const float OF[NN]={-118.f,92.f,128.f,-150.f,24.f};    /* quanto passa lontano dal centro */
#define S0 (-(RR+30.f))
#define S1 (RR-64.f)
